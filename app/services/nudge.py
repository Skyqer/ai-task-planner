"""Nudge / Accountability service to periodically check on users."""

from datetime import datetime, timezone
import logging
from sqlalchemy import select, update
from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from app.db.engine import async_session_factory
from app.models.user import UserORM
from app.models.task import TaskORM, TaskStatus
from app.utils.i18n import get_text

logger = logging.getLogger(__name__)

class NudgeService:
    def __init__(self, bot: Bot):
        self.bot = bot
        
    async def run_nudge_check(self):
        """Check for users who need nudging and send accountability messages."""
        logger.info("Running accountability nudge check")
        
        async with async_session_factory() as session:
            # Get all users who have nudge_enabled = True
            result = await session.execute(select(UserORM).where(UserORM.nudge_enabled.is_(True), UserORM.is_guest.is_(False)))
            users = result.scalars().all()
            
            from app.utils.timezone import get_local_timezone
            
            for user in users:
                # Get user local time
                tz = get_local_timezone(user.timezone if hasattr(user, 'timezone') else "Europe/Kyiv")
                now = datetime.now(tz)
                
                # Nudges only between 10:00 and 20:00
                if now.hour < 10 or now.hour >= 20:
                    continue
                    
                # Check if enough time has passed since last nudge
                freq_hours = user.nudge_frequency
                if not freq_hours:
                    continue
                    
                last_nudge = user.last_nudge_at
                now_utc = datetime.now(timezone.utc)
                if last_nudge and (now_utc - last_nudge).total_seconds() < freq_hours * 3600:
                    continue
                    
                # Find an active task to nudge about
                task_res = await session.execute(
                    select(TaskORM)
                    .where(TaskORM.user_id == user.id, TaskORM.status == TaskStatus.IN_PROGRESS)
                    .limit(1)
                )
                task = task_res.scalar_one_or_none()
                
                if not task:
                    task_res = await session.execute(
                        select(TaskORM)
                        .where(TaskORM.user_id == user.id, TaskORM.status == TaskStatus.CREATED)
                        .limit(1)
                    )
                    task = task_res.scalar_one_or_none()
                
                if not task:
                    # No active tasks to nudge about
                    continue
                    
                # Send nudge
                try:
                    await self._send_nudge(user, task)
                    # Update last nudge time
                    await session.execute(
                        update(UserORM).where(UserORM.id == user.id).values(last_nudge_at=now_utc)
                    )
                    await session.commit()
                except Exception as e:
                    logger.error(f"Failed to send nudge to user {user.id}: {e}")
                    await session.rollback()

    async def _send_nudge(self, user: UserORM, task: TaskORM):
        """Send the nudge message to Telegram with inline buttons."""
        lang = user.language
        text = get_text("nudge_message", lang, task_title=task.title)
        
        from app.transport.telegram.callbacks import NudgeActionCallback
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text("btn_done", lang), 
                    callback_data=NudgeActionCallback(action="done", task_id=str(task.id)).pack()
                )
            ],
            [
                InlineKeyboardButton(
                    text=get_text("btn_progress", lang), 
                    callback_data=NudgeActionCallback(action="prog", task_id=str(task.id)).pack()
                )
            ],
            [
                InlineKeyboardButton(
                    text=get_text("btn_procrastinate", lang), 
                    callback_data=NudgeActionCallback(action="proc", task_id=str(task.id)).pack()
                )
            ]
        ])
        
        await self.bot.send_message(chat_id=user.id, text=text, reply_markup=keyboard)
