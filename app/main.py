"""FastAPI application entry point with full lifespan management."""

from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.db.engine import engine
from app.llm.factory import get_llm_provider
from app.models import Base
from app.services.memory import MemoryManager
from app.services.planner import CorePlanner
from app.services.priority import PriorityEngine
from app.services.scheduler import SchedulerService
from app.services.weather import WeatherService
from app.services.constraints import ConstraintService
from app.services.timeline import TimelineEngine
from app.services.voice import VoiceTranscriptionService
from app.transport.api.routes import api_router, set_planner

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-5s  %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
# Silence noisy third-party loggers
logging.getLogger("apscheduler.executors.default").setLevel(logging.WARNING)
logging.getLogger("apscheduler.scheduler").setLevel(logging.WARNING)
logging.getLogger("aiogram.event").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("watchfiles").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage startup/shutdown of all subsystems."""
    # ── Startup ──────────────────────────────────────────────────────

    # 1. Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created")

    # 2. Initialize LLM provider
    llm = get_llm_provider(settings)
    logger.info("LLM provider: %s", settings.llm_provider)

    # 3. Initialize services
    weather = WeatherService(settings)
    priority = PriorityEngine(settings.timezone)
    memory = MemoryManager(settings, llm)
    constraints = ConstraintService()
    planner = CorePlanner(
        llm=llm,
        weather=weather,
        memory=memory,
        priority=priority,
        constraints=constraints,
        timezone_name=settings.timezone,
    )
    
    from app.services.rescheduler import ReschedulerService
    timeline = TimelineEngine(constraints, settings.timezone, weather)
    if settings.whisper_enabled:
        voice = VoiceTranscriptionService(
            model_size=settings.whisper_model_size,
            unload_seconds=settings.whisper_unload_seconds,
        )
        logger.info("Whisper voice transcription enabled (model=%s)", settings.whisper_model_size)
    else:
        voice = None
        logger.info("Whisper voice transcription disabled (WHISPER_ENABLED=false)")
    rescheduler = ReschedulerService(timeline, settings.timezone)

    app.state.planner = planner
    app.state.timeline = timeline
    app.state.voice = voice

    # 4. Set planner for REST API
    set_planner(planner)

    # 5. Start scheduler
    scheduler = SchedulerService(settings)

    # 6. Start Telegram bot (if token configured)
    bot_task = None
    bot = None
    dp = None

    if settings.telegram_bot_token:
        from aiogram.types import Update
        from app.transport.telegram.bot import create_bot, create_dispatcher
        from app.transport.telegram.middlewares import DatabaseMiddleware, DependencyMiddleware, LoggingMiddleware

        bot = create_bot(settings)
        dp = create_dispatcher()

        # Set up Telegram error notifications (ERROR + CRITICAL → admin chat)
        from app.transport.telegram.error_notifier import setup_error_notifier
        setup_error_notifier(bot, settings.telegram_admin_chat_id)

        # Inject dependencies via middleware
        dp.message.middleware(LoggingMiddleware())
        dp.callback_query.middleware(LoggingMiddleware())
        dp.update.middleware(DatabaseMiddleware())
        dp.update.middleware(DependencyMiddleware({
            "planner": planner,
            "timeline": timeline,
            "voice": voice,
            "constraint_service": constraints,
        }))

        # Register bot commands in the Telegram menu
        from aiogram.types import BotCommand
        await bot.set_my_commands([
            BotCommand(command="start", description="Registration + welcome"),
            BotCommand(command="tasks", description="Active tasks list"),
            BotCommand(command="done", description="Mark task as completed"),
            BotCommand(command="cancel", description="Cancel task"),
            BotCommand(command="delete", description="Delete task"),
            BotCommand(command="describe", description="Add description to task"),
            BotCommand(command="morning", description="Morning brief (weather + day plan)"),
            BotCommand(command="timeline", description="Day schedule"),
            BotCommand(command="recurring", description="Manage recurring tasks"),
            BotCommand(command="stats", description="Statistics"),
            BotCommand(command="help", description="Show all commands"),
        ])
        logger.info("Bot commands registered with Telegram")

        # Set up notification callback for scheduler
        class TelegramNotifier:
            @property
            def bot(self):
                return bot
                
            async def send(self, user_id: int, message: str) -> None:
                try:
                    await bot.send_message(user_id, message, parse_mode="HTML")
                except Exception as exc:
                    logger.error("Telegram send failed: %s", exc)
                    
            async def send_with_keyboard(self, user_id: int, message: str, keyboard) -> None:
                try:
                    await bot.send_message(user_id, message, parse_mode="HTML", reply_markup=keyboard)
                except Exception as exc:
                    logger.error("Telegram send with keyboard failed: %s", exc)

        scheduler.set_notifier(TelegramNotifier())
        scheduler.set_rescheduler(rescheduler)
        scheduler.start()

        if settings.bot_mode == "polling":
            bot_task = asyncio.create_task(dp.start_polling(bot))
            logger.info("Telegram bot polling started")

        elif settings.bot_mode == "webhook":
            webhook_url = settings.webhook_url.rstrip("/") + "/telegram/webhook"
            await bot.set_webhook(
                url=webhook_url,
                secret_token=settings.webhook_secret or None,
            )
            logger.info("Telegram webhook set: %s", webhook_url)

            # Add webhook endpoint
            @app.post("/telegram/webhook")
            async def telegram_webhook(update: dict):
                tg_update = Update(**update)
                await dp.feed_update(bot, tg_update)
                return {"ok": True}

    else:
        scheduler.start()
        logger.warning("TELEGRAM_BOT_TOKEN not set — bot disabled")

    logger.info("Application started")
    yield

    # ── Shutdown ─────────────────────────────────────────────────────
    scheduler.shutdown()

    if bot_task:
        bot_task.cancel()
        try:
            await bot_task
        except asyncio.CancelledError:
            pass

    if bot:
        await bot.session.close()

    await engine.dispose()
    logger.info("Application stopped")



app = FastAPI(
    title="Task Planner",
    description="AI-powered personal task planner",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(ProxyHeadersMiddleware, trusted_hosts="*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://tasks.whsyxo.dev", "http://localhost:8000", "http://127.0.0.1:8000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

app.include_router(api_router)
app.mount("/", StaticFiles(directory="static", html=True), name="static")
