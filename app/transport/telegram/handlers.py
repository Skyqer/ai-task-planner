"""Telegram message and command handlers."""

from __future__ import annotations

import logging
import tempfile
import uuid
from pathlib import Path

from aiogram import F, Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import repository as repo
from app.transport.telegram.states import VoiceInputState
from app.transport.telegram.formatter import (
    format_planner_response,
    format_task_list,
    format_timeline,
    format_recurrence_list,
    format_stats,
    get_main_keyboard,
    get_tasks_keyboard,
    get_recurrences_keyboard,
)
from app.transport.telegram.callbacks import (
    TaskActionCallback,
    ReminderAckCallback,
    VoiceConfirmCallback,
    RecurrenceActionCallback,
    RescheduleActionCallback,
)

logger = logging.getLogger(__name__)
router = Router()


# ── Commands ─────────────────────────────────────────────────────────────────


@router.message(Command("start"))
async def cmd_start(message: types.Message, session: AsyncSession, constraint_service=None) -> None:
    """Welcome message + user registration."""
    if not message.from_user:
        return

    await repo.get_or_create_user(
        session,
        user_id=message.from_user.id,
        username=message.from_user.username,
    )
    # Create default constraints if none exist
    if constraint_service:
        await constraint_service.ensure_defaults(session, message.from_user.id)

    await message.answer(
        "👋 Hello! I am your AI task planner.\n\n"
        "Just write or send a voice message about what needs to be done, and I will break it down into tasks.\n\n"
        "You can use the buttons below or send commands.",
        reply_markup=get_main_keyboard(),
    )


@router.message(Command("tasks"))
async def cmd_tasks(message: types.Message, session: AsyncSession) -> None:
    """List active tasks."""
    if not message.from_user:
        return

    tasks = await repo.get_active_tasks(session, message.from_user.id)

    if not tasks:
        await message.answer("📋 No active tasks.")
        return

    text = format_task_list(tasks)
    await message.answer(text, reply_markup=get_tasks_keyboard(tasks))


@router.message(Command("done"))
async def cmd_done(message: types.Message, session: AsyncSession) -> None:
    """Mark a task as completed. Usage: /done <task_number>"""
    if not message.from_user:
        return

    await _change_task_status(message, session, "completed")


@router.message(Command("cancel"))
async def cmd_cancel(message: types.Message, session: AsyncSession) -> None:
    """Cancel a task. Usage: /cancel <task_number>"""
    if not message.from_user:
        return

    await _change_task_status(message, session, "cancelled")


@router.message(Command("delete"))
async def cmd_delete(message: types.Message, session: AsyncSession) -> None:
    """Soft-delete a task. Usage: /delete <task_number>"""
    if not message.from_user:
        return

    args = (message.text or "").split(maxsplit=1)
    if len(args) < 2 or not args[1].strip().isdigit():
        await message.answer("Usage: /delete [task number]")
        return

    idx = int(args[1].strip()) - 1
    tasks = await repo.get_active_tasks(session, message.from_user.id)
    if idx < 0 or idx >= len(tasks):
        await message.answer(f"No task with number {idx + 1}.")
        return

    task = tasks[idx]
    await repo.soft_delete_task(session, task.id)
    await message.answer(f"🗑 Deleted: {task.title}")


@router.message(Command("morning"))
async def cmd_morning(message: types.Message, session: AsyncSession, planner=None) -> None:
    """Trigger morning briefing manually."""
    if not message.from_user:
        return

    if not planner:
        await message.answer("⚠️ Planner is not initialized.")
        return

    response = await planner.process_message(
        session, message.from_user.id, "woke up"
    )

    text = format_planner_response(response)
    await message.answer(text, reply_markup=get_main_keyboard())


@router.message(Command("timeline"))
async def cmd_timeline(message: types.Message, session: AsyncSession, timeline=None) -> None:
    """Show day timeline / schedule."""
    if not message.from_user:
        return

    if not timeline:
        await message.answer("⚠️ Timeline Engine is not initialized.")
        return

    day_timeline = await timeline.build_day(session, message.from_user.id)

    text = format_timeline(day_timeline)
    await message.answer(text, reply_markup=get_main_keyboard())


@router.message(Command("recurring"))
async def cmd_recurring(message: types.Message, session: AsyncSession) -> None:
    """Show and manage recurring tasks."""
    if not message.from_user:
        return

    recurrences = await repo.get_active_recurrences(session, message.from_user.id)

    text = format_recurrence_list(recurrences)
    markup = get_recurrences_keyboard(recurrences)
    await message.answer(text, reply_markup=markup)


@router.message(Command("stats"))
async def cmd_stats(message: types.Message, session: AsyncSession) -> None:
    """Show user or system statistics. Usage: /stats or /stats sys"""
    if not message.from_user:
        return

    args = (message.text or "").split()
    
    # System stats
    if len(args) > 1 and args[1].lower() == "sys":
        import time
        import psutil
        from sqlalchemy import select, func
        from app.config import settings
        from app.models.user import UserORM
        from app.models.task import TaskORM
        from app.transport.telegram.formatter import format_sys_stats
        
        proc = psutil.Process()
        uptime_seconds = time.time() - proc.create_time()
        hours, rem = divmod(uptime_seconds, 3600)
        minutes, _ = divmod(rem, 60)
        uptime_str = f"{int(hours)}h {int(minutes)}m"
        
        ram_mb = proc.memory_info().rss / (1024 * 1024)
        
        users_count = await session.scalar(select(func.count(UserORM.id))) or 0
        tasks_count = await session.scalar(select(func.count(TaskORM.id))) or 0
        
        text = format_sys_stats(uptime_str, ram_mb, users_count, tasks_count, settings.whisper_enabled)
        await message.answer(text, reply_markup=get_main_keyboard())
        return

    # User stats
    from app.services.statistics import StatisticsService
    stats_service = StatisticsService()
    
    period = "all_time"
    if len(args) > 1 and args[1].lower() in ("today", "week", "month"):
        period = args[1].lower()
        
    stats = await stats_service.get_stats(session, message.from_user.id, period)

    text = format_stats(stats)
    await message.answer(text, reply_markup=get_main_keyboard())


@router.message(Command("describe"))
async def cmd_describe(message: types.Message, session: AsyncSession) -> None:
    """Add or update a description for a task. Usage: /describe <number> <text>"""
    if not message.from_user:
        return

    args = (message.text or "").split(maxsplit=2)
    if len(args) < 3 or not args[1].strip().isdigit():
        await message.answer("Usage: /describe [task number] [description text]\n\nExample: /describe 1 Review the pull request and fix edge cases")
        return

    idx = int(args[1].strip()) - 1
    description = args[2].strip()

    # Validate max 250 words
    word_count = len(description.split())
    if word_count > 250:
        await message.answer(f"⚠️ Description too long ({word_count} words). Maximum is 250 words.")
        return

    tasks = await repo.get_active_tasks(session, message.from_user.id)
    if idx < 0 or idx >= len(tasks):
        await message.answer(f"No task with number {idx + 1}.")
        return

    task = tasks[idx]
    await repo.update_task(session, task.id, details=description)
    await message.answer(f"📝 Description updated for: <b>{task.title}</b>\n\n<i>{description}</i>")


@router.message(Command("help"))
async def cmd_help(message: types.Message) -> None:
    """Show list of all available commands."""
    help_text = (
        "📖 <b>Available commands</b>\n\n"
        "/start — Registration + welcome\n"
        "/tasks — Active tasks list with inline buttons\n"
        "/done &lt;number&gt; — Mark task as completed\n"
        "/cancel &lt;number&gt; — Cancel task\n"
        "/delete &lt;number&gt; — Delete task\n"
        "/describe &lt;number&gt; &lt;text&gt; — Add description to a task (max 250 words)\n"
        "/morning — Morning brief (weather + day plan)\n"
        "/timeline — Day schedule (constraints + free windows)\n"
        "/recurring — Manage recurring tasks\n"
        "/stats — Statistics (today / week / month / all_time)\n"
        "/stats sys — System statistics (uptime, RAM, users, tasks)\n"
        "/help — Show this message\n\n"
        "💡 You can also just write text or send a voice message about what needs to be done, "
        "and the AI planner will break it down into tasks."
    )
    await message.answer(help_text, reply_markup=get_main_keyboard())


# ── Voice Handler ────────────────────────────────────────────────────────────


@router.message(F.voice)
async def handle_voice(message: types.Message, session: AsyncSession, state: FSMContext, voice=None, planner=None) -> None:
    """Handle voice messages — transcribe and pipe through planner."""
    if not message.from_user or not message.voice:
        return

    if not voice:
        await message.answer("⚠️ Голосовые сообщения временно недоступны.")
        return

    await message.answer("🎤 Recognizing voice message...")

    bot = message.bot
    if not bot:
        return

    try:
        file = await bot.get_file(message.voice.file_id)
        if not file or not file.file_path:
            await message.answer("❌ Failed to download voice message.")
            return

        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
            tmp_path = Path(tmp.name)
            await bot.download_file(file.file_path, destination=tmp)

        result = await voice.transcribe(tmp_path)
        tmp_path.unlink(missing_ok=True)

        if not result.text:
            await message.answer("❌ Failed to recognize voice message. Please try again.")
            return

        lang_label = {"ru": "🇷🇺", "uk": "🇺🇦", "en": "🇬🇧"}.get(result.language, "🌐")

        if result.low_confidence:
            from aiogram.utils.keyboard import InlineKeyboardBuilder
            builder = InlineKeyboardBuilder()
            builder.button(
                text="✅ Yes, correct",
                callback_data=VoiceConfirmCallback(
                    action="confirm", user_id=message.from_user.id, msg_id=message.message_id
                ).pack(),
            )
            builder.button(
                text="❌ No, I will type",
                callback_data=VoiceConfirmCallback(
                    action="reject", user_id=message.from_user.id, msg_id=message.message_id
                ).pack(),
            )
            builder.adjust(2)

            # Store the text in FSM state
            await state.set_state(VoiceInputState.waiting_for_confirmation)
            await state.update_data(transcribed_text=result.text)

            await message.answer(
                f"🎤 Recognized {lang_label} (confidence: {result.confidence:.0%}):\n\n"
                f"<i>{result.text}</i>\n\n"
                f"Is this correct?",
                reply_markup=builder.as_markup(),
            )
            return

        await message.answer(f"🎤 Recognized {lang_label}:\n<i>{result.text}</i>")

        if planner:
            response = await planner.process_message(session, message.from_user.id, result.text)
            text = format_planner_response(response)
            await message.answer(text, reply_markup=get_main_keyboard())

    except Exception as exc:
        logger.error("Voice processing failed: %s", exc)
        await message.answer("❌ Voice processing error.")


@router.callback_query(VoiceConfirmCallback.filter())
async def handle_voice_confirm(
    callback: types.CallbackQuery, 
    callback_data: VoiceConfirmCallback, 
    session: AsyncSession, 
    state: FSMContext, 
    planner=None
) -> None:
    """Handle voice transcription confirmation."""
    if not callback.message:
        return

    if callback_data.action == "reject":
        await state.clear()
        await callback.answer("Okay, type the text manually.")
        try:
            await callback.message.edit_text(callback.message.text + "\n\n❌ <b>Rejected</b>")
        except Exception:
            pass
        return

    # User confirmed
    data = await state.get_data()
    text = data.get("transcribed_text")
    await state.clear()

    if not text:
        await callback.answer("Text not found, try sending again.", show_alert=True)
        try:
            await callback.message.edit_text(callback.message.text + "\n\n❌ <b>Text not found</b>")
        except Exception:
            pass
        return

    await callback.answer()
    try:
        await callback.message.edit_text(callback.message.text + "\n\n⏳ <b>Processing...</b>")
    except Exception:
        pass

    if planner:
        response = await planner.process_message(session, callback.from_user.id, text)
        reply = format_planner_response(response)
        try:
            new_text = callback.message.text.replace("⏳ Обрабатываю...", reply)
            if new_text == callback.message.text:
                new_text = callback.message.text + f"\n\n{reply}"
            await callback.message.edit_text(new_text)
        except Exception:
            await callback.message.answer(reply, reply_markup=get_main_keyboard())


# ── Callback Handlers ────────────────────────────────────────────────────────


@router.callback_query(TaskActionCallback.filter())
async def handle_task_action(
    callback: types.CallbackQuery, callback_data: TaskActionCallback, session: AsyncSession
) -> None:
    """Handle inline button clicks for tasks."""
    if not callback.message:
        return

    try:
        task_uuid = uuid.UUID(callback_data.task_id)
    except ValueError:
        await callback.answer("Error: invalid task ID.")
        return

    if callback_data.action == "done":
        from app.services.dependencies import DependencyService
        dep_service = DependencyService()
        if not await dep_service.can_complete(session, task_uuid):
            await callback.answer("⏳ First complete previous tasks!", show_alert=True)
            return
            
        from app.models.task import TaskORM
        from datetime import datetime, timezone
        task = await session.get(TaskORM, task_uuid)
        await repo.mark_completed(session, task_uuid)
        if task:
            await repo.log_task_completion(
                session,
                callback.from_user.id,
                task_uuid,
                task.type.value if task.type else "other",
                datetime.now(timezone.utc)
            )
        await callback.answer("✅ Completed!")
    elif callback_data.action == "delete":
        await repo.soft_delete_task(session, task_uuid)
        await callback.answer("🗑 Deleted.")

    tasks = await repo.get_active_tasks(session, callback.fromuser_id if hasattr(callback, 'fromuser_id') else callback.from_user.id)
    text = format_task_list(tasks)
    markup = get_tasks_keyboard(tasks)

    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except Exception:
        pass


@router.callback_query(ReminderAckCallback.filter())
async def handle_reminder_ack(
    callback: types.CallbackQuery, callback_data: ReminderAckCallback, session: AsyncSession
) -> None:
    """Handle reminder acknowledge button."""
    if not callback.message:
        return

    try:
        reminder_uuid = uuid.UUID(callback_data.reminder_id)
    except ValueError:
        await callback.answer("Error: invalid ID.")
        return

    reminder = await repo.acknowledge_reminder(session, reminder_uuid)

    if reminder:
        await callback.answer("✅ Confirmed!")
        try:
            await callback.message.edit_text(
                callback.message.text + "\n\n✅ <b>Confirmed</b>",
            )
        except Exception:
            pass
    else:
        await callback.answer("Reminder not found.")


@router.callback_query(RecurrenceActionCallback.filter())
async def handle_recurrence_action(
    callback: types.CallbackQuery, callback_data: RecurrenceActionCallback, session: AsyncSession
) -> None:
    """Handle inline button clicks for recurrences."""
    if not callback.message:
        return

    try:
        recur_uuid = uuid.UUID(callback_data.recur_id)
    except ValueError:
        await callback.answer("Error: invalid ID.")
        return

    if callback_data.action == "cancel":
        success = await repo.cancel_recurrence(session, recur_uuid)
        if success:
            await callback.answer("❌ Recurring task cancelled.")
        else:
            await callback.answer("Task not found.")

    recurrences = await repo.get_active_recurrences(session, callback.from_user.id)
    text = format_recurrence_list(recurrences)
    markup = get_recurrences_keyboard(recurrences)

    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except Exception:
        pass


@router.callback_query(RescheduleActionCallback.filter())
async def handle_reschedule_action(
    callback: types.CallbackQuery, callback_data: RescheduleActionCallback, session: AsyncSession, timeline=None
) -> None:
    """Handle inline button clicks for rescheduling."""
    if not callback.message:
        return
        
    if callback_data.action == "d":
        await callback.answer("Left unchanged.")
        try:
            await callback.message.edit_text(callback.message.text + "\n\n❌ <b>Left unchanged</b>")
        except Exception:
            pass
        return
        
    from datetime import datetime
    try:
        # Parse compact time format: YYYYMMDDTHHMMSS
        new_time = datetime.strptime(callback_data.new_time, "%Y%m%dT%H%M%S")
    except ValueError:
        await callback.answer("Error: invalid time format.")
        return
    
    # Restore UUID dashes from compact 32-char hex
    raw_id = callback_data.task_id
    if len(raw_id) == 32 and "-" not in raw_id:
        task_id_str = f"{raw_id[:8]}-{raw_id[8:12]}-{raw_id[12:16]}-{raw_id[16:20]}-{raw_id[20:]}"
    else:
        task_id_str = raw_id
        
    from app.services.rescheduler import ReschedulerService
    if not timeline:
        await callback.answer("Error: Timeline is not initialized.")
        return
        
    rescheduler = ReschedulerService(timeline)
    success = await rescheduler.apply_suggestion(session, task_id_str, new_time)
        
    if success:
        await callback.answer("✅ Task rescheduled!")
        try:
            await callback.message.edit_text(callback.message.text + "\n\n✅ <b>Rescheduled</b>")
        except Exception:
            pass
    else:
        await callback.answer("Error: failed to reschedule task.")


# ── Text Handler (catch-all, must be last) ───────────────────────────────────


@router.message()
async def handle_text(message: types.Message, session: AsyncSession, planner=None, timeline=None) -> None:
    """Handle any text message — pass to core planner."""
    if not message.from_user or not message.text:
        return

    text_val = message.text.strip()
    # Call appropriate commands instead of redefining logic
    if text_val == "📋 My tasks":
        await cmd_tasks(message, session)
        return
    if text_val == "🌅 My day":
        await cmd_morning(message, session, planner)
        return
    if text_val == "📅 Schedule":
        await cmd_timeline(message, session, timeline)
        return
    if text_val == "🔄 Recurring":
        await cmd_recurring(message, session)
        return
    if text_val == "📊 Statistics":
        await cmd_stats(message, session)
        return
    if text_val == "❓ Help":
        await cmd_help(message)
        return

    if not planner:
        await message.answer("⚠️ Planner is not initialized.")
        return

    response = await planner.process_message(
        session, message.from_user.id, message.text
    )

    text = format_planner_response(response)
    await message.answer(text, reply_markup=get_main_keyboard())


# ── Helpers ──────────────────────────────────────────────────────────────────


async def _change_task_status(message: types.Message, session: AsyncSession, action: str) -> None:
    """Helper to complete or cancel a task by number."""
    args = (message.text or "").split(maxsplit=1)
    if len(args) < 2 or not args[1].strip().isdigit():
        await message.answer(f"Usage: /{action.split('_')[0]} [номер задачи]")
        return

    idx = int(args[1].strip()) - 1
    tasks = await repo.get_active_tasks(session, message.from_user.id)
    if idx < 0 or idx >= len(tasks):
        await message.answer(f"No task with number {idx + 1}.")
        return

    task = tasks[idx]
    if action == "completed":
        from app.services.dependencies import DependencyService
        dep_service = DependencyService()
        if not await dep_service.can_complete(session, task.id):
            await message.answer(f"⏳ Cannot complete '{task.title}'. First complete previous tasks!")
            return
            
        await repo.mark_completed(session, task.id)
        from datetime import datetime, timezone
        await repo.log_task_completion(
            session,
            message.from_user.id,
            task.id,
            task.type.value if task.type else "other",
            datetime.now(timezone.utc)
        )
        await message.answer(f"✅ Completed: {task.title}")
    else:
        await repo.mark_cancelled(session, task.id)
        await message.answer(f"❌ Cancelled: {task.title}")

from app.transport.telegram.callbacks import NudgeActionCallback
from app.utils.i18n import get_text

@router.callback_query(NudgeActionCallback.filter())
async def on_nudge_action(
    call: types.CallbackQuery,
    callback_data: NudgeActionCallback,
    session: AsyncSession,
    planner=None,
) -> None:
    """Handle nudge responses."""
    import uuid
    from app.models.task import TaskORM, TaskStatus
    from app.models.user import UserORM
    
    task_id = uuid.UUID(callback_data.task_id)
    task = await session.get(TaskORM, task_id)
    if not task:
        await call.answer("Task not found")
        return
        
    user = await session.get(UserORM, task.user_id)
    lang = user.language if user else "ru"
    
    if callback_data.action == "done":
        task.status = TaskStatus.COMPLETED
        await session.commit()
        await call.message.edit_text(f"✅ {task.title}\n\n{get_text('nudge_done', lang)}")
    elif callback_data.action == "prog":
        task.estimated_minutes = (task.estimated_minutes or 30) + 15
        task.status = TaskStatus.IN_PROGRESS
        await session.commit()
        await call.message.edit_text(f"⏳ {task.title}\n\n{get_text('nudge_progress', lang)}")
    elif callback_data.action == "proc":
        msg = get_text('nudge_procrastinate', lang)
        if planner:
            from app.llm.prompts import PROCRASTINATION_PROMPT
            system = PROCRASTINATION_PROMPT.format(task_title=task.title, language=lang)
            try:
                ironic_msg = await planner._llm.generate(system_prompt=system, user_message="Generate the message.")
                if ironic_msg:
                    msg = ironic_msg
            except Exception as e:
                logger.error(f"Failed to generate ironic msg: {e}")
                
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="Разбить задачу на мелкие шаги" if lang == "ru" else "Break it down", callback_data=f"decompose:{task.id}")
        ]])
        await call.message.edit_text(f"😅 {task.title}\n\n{msg}", reply_markup=kb)
        
    await call.answer()

@router.callback_query(lambda c: c.data and c.data.startswith("decompose:"))
async def on_decompose(call: types.CallbackQuery, session: AsyncSession, planner=None):
    """Handle decompose action from Nudge procrastination."""
    task_id = call.data.split(":")[1]
    
    if not planner:
        await call.answer("Planner service unavailable")
        return
        
    await call.message.edit_reply_markup(reply_markup=None)
    await call.answer("Декомпозирую задачу..." if lang == "ru" else "Decomposing task...")
    
    await planner.process_message(session, call.from_user.id, f"Разбей задачу с id {task_id} на мелкие шаги")
    await call.message.answer("Задача отправлена на декомпозицию. Ожидайте новых подзадач." if lang == "ru" else "Task sent for decomposition.")

@router.message(Command("lang"))
async def cmd_lang(message: types.Message, session: AsyncSession) -> None:
    from app.models.user import UserORM
    user = await session.get(UserORM, message.from_user.id)
    if not user:
        return
    user.language = "en" if user.language == "ru" else "ru"
    await session.commit()
    await message.answer(f"Language changed to {user.language}")
