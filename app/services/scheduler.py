"""Scheduler subsystem — reminders, morning briefs, recurring tasks."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Protocol

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.config import Settings
from app.db.engine import async_session_factory
from app.db import repository as repo

logger = logging.getLogger(__name__)


class NotificationCallback(Protocol):
    """Interface for sending notifications to users."""
    
    @property
    def bot(self) -> Any: ...

    async def send(self, user_id: int, message: str) -> None: ...

    async def send_with_keyboard(
        self, user_id: int, message: str, keyboard: Any
    ) -> None: ...


class SchedulerService:
    """APScheduler-based scheduler for periodic tasks."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._scheduler = AsyncIOScheduler()
        self._notifier: NotificationCallback | None = None
        self._rescheduler = None
        
    def set_rescheduler(self, rescheduler) -> None:
        """Set the rescheduler service."""
        self._rescheduler = rescheduler

    def set_notifier(self, notifier: NotificationCallback) -> None:
        """Set the notification callback (e.g., Telegram sender)."""
        self._notifier = notifier

    def start(self) -> None:
        """Register all jobs and start the scheduler."""
        self._scheduler.add_job(
            self._check_upcoming_deadlines,
            "interval",
            minutes=15,
            id="check_deadlines",
            replace_existing=True,
        )
        self._scheduler.add_job(
            self._check_pending_reminders,
            "interval",
            minutes=1,
            id="check_reminders",
            replace_existing=True,
        )

        self._scheduler.add_job(
            self._create_recurring_tasks,
            "interval",
            minutes=15,
            id="recurring_tasks",
            replace_existing=True,
        )
        
        self._scheduler.add_job(
            self._run_nudges,
            "interval",
            minutes=30,
            id="nudge_check",
            replace_existing=True,
        )
        self._scheduler.add_job(
            self._cleanup_old_messages,
            "cron",
            hour=3,
            minute=0,
            id="cleanup_messages",
            replace_existing=True,
        )
        self._scheduler.add_job(
            self._check_rescheduling,
            "interval",
            hours=2,
            id="check_rescheduling",
            replace_existing=True,
        )
        self._scheduler.start()
        logger.info("Scheduler started with %d jobs", len(self._scheduler.get_jobs()))

    def shutdown(self) -> None:
        """Gracefully shut down the scheduler."""
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            logger.info("Scheduler stopped")

    async def _check_upcoming_deadlines(self) -> None:
        """Find tasks with deadlines within 1 hour and send reminders."""
        if not self._notifier:
            return

        from app.utils.timezone import get_local_timezone
        tz = get_local_timezone(self._settings.timezone)

        now = datetime.now(tz)
        threshold = now + timedelta(hours=1)

        async with async_session_factory() as session:
            tasks = await repo.get_tasks_with_upcoming_deadlines(session, threshold)
            for task in tasks:
                if not task.deadline_date or not task.deadline_time:
                    continue

                deadline_dt = datetime.combine(
                    task.deadline_date, task.deadline_time, tzinfo=tz
                )
                remaining = deadline_dt - now

                if timedelta(0) < remaining <= timedelta(hours=1):
                    mins = int(remaining.total_seconds() / 60)
                    msg = (
                        f"⏰ Reminder: '{task.title}' — "
                        f"дедлайн через {mins} min "
                        f"({task.deadline_time.strftime('%H:%M')})"
                    )
                    try:
                        await self._notifier.send(task.user_id, msg)
                    except Exception as exc:
                        logger.error("Failed to send reminder: %s", exc)

    async def _check_pending_reminders(self) -> None:
        """Find pending/sent reminders that need to be delivered."""
        if not self._notifier:
            return

        from datetime import timezone as tz_module
        from app.models.task import TaskORM, TaskStatus
        now_utc = datetime.now(tz_module.utc)

        async with async_session_factory() as session:
            # We fetch reminders due up to 'now'
            reminders = await repo.get_pending_reminders(session, now_utc)
            
            for reminder in reminders:
                # Check if the task is still active — skip if completed/cancelled/deleted
                task = await session.get(TaskORM, reminder.task_id)
                if not task or task.is_deleted or task.status in (
                    TaskStatus.COMPLETED, TaskStatus.CANCELLED
                ):
                    # Auto-acknowledge stale reminders
                    await repo.acknowledge_reminder(session, reminder.id)
                    continue

                # Skip if recently sent (retry every 30 mins for non-acknowledged)
                if reminder.last_sent_at:
                    last_sent_utc = reminder.last_sent_at
                    if last_sent_utc.tzinfo is None:
                        last_sent_utc = last_sent_utc.replace(tzinfo=tz_module.utc)
                    if (now_utc - last_sent_utc) < timedelta(minutes=30):
                        continue

                # Mark as SENT *before* sending to prevent duplicate sends
                # from concurrent scheduler ticks
                await repo.update_reminder_sent(session, reminder.id)

                msg = f"🔔 Reminder:\n<b>{reminder.task_title}</b>"
                
                try:
                    from app.transport.telegram.formatter import get_reminder_keyboard
                    
                    if hasattr(self._notifier, "send_with_keyboard"):
                        await self._notifier.send_with_keyboard(
                            reminder.user_id, 
                            msg, 
                            get_reminder_keyboard(str(reminder.id))
                        )
                    else:
                        await self._notifier.send(reminder.user_id, msg)
                except Exception as exc:
                    logger.error("Failed to send reminder %s: %s", reminder.id, exc)

    async def _create_recurring_tasks(self) -> None:
        """Check RecurrenceORM and create new task instances."""
        from app.models.task import RecurrenceORM, TaskORM, TaskStatus

        from app.utils.timezone import get_local_timezone
        tz = get_local_timezone(self._settings.timezone)

        now = datetime.now(tz)

        async with async_session_factory() as session:
            from sqlalchemy import select
            stmt = select(RecurrenceORM).where(
                RecurrenceORM.is_active.is_(True),
                RecurrenceORM.next_run <= now,
            )
            result = await session.execute(stmt)
            recurrences = result.scalars().all()

            for rec in recurrences:
                # Load the template task
                template = await session.get(TaskORM, rec.task_id)
                if not template:
                    rec.is_active = False
                    continue

                # Create a new task instance
                await repo.create_task(
                    session,
                    user_id=template.user_id,
                    title=template.title,
                    details=template.details,
                    type=template.type,
                    priority=template.priority,
                    estimated_minutes=template.estimated_minutes,
                    weather_sensitive=template.weather_sensitive,
                    tags=template.tags,
                    status=TaskStatus.CREATED,
                )

                # Advance next_run
                rec.next_run = self._calc_next_run(rec.pattern, now)
                await session.commit()

                logger.info("Created recurring task: %s", template.title)

    @staticmethod
    def _calc_next_run(pattern: str, from_dt: datetime) -> datetime:
        """Calculate next run from a pattern string."""
        pattern = pattern.lower().strip()
        
        # Helper to get the next specific weekday
        def next_weekday(d: datetime, weekday: int) -> datetime:
            days_ahead = weekday - d.weekday()
            if days_ahead <= 0:  # Target day already happened this week
                days_ahead += 7
            return d + timedelta(days=days_ahead)

        if pattern == "daily":
            return from_dt + timedelta(days=1)
            
        if pattern == "workdays":
            next_d = from_dt + timedelta(days=1)
            while next_d.weekday() >= 5:  # 5=Sat, 6=Sun
                next_d += timedelta(days=1)
            return next_d
            
        if pattern.startswith("weekly:"):
            # e.g., weekly:mon,wed,fri
            parts = pattern.split(":")
            if len(parts) > 1:
                days_str = parts[1].split(",")
                day_map = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
                target_days = [day_map[d.strip()] for d in days_str if d.strip() in day_map]
                if target_days:
                    target_days.sort()
                    current_weekday = from_dt.weekday()
                    
                    # Find the next day in the list that is > current_weekday
                    for td in target_days:
                        if td > current_weekday:
                            return next_weekday(from_dt, td)
                            
                    # If none found in current week, pick the first day of next week
                    return next_weekday(from_dt, target_days[0])

        if pattern.startswith("weekly"):
            return from_dt + timedelta(weeks=1)
            
        if pattern.startswith("monthly"):
            try:
                if ":" in pattern:
                    day_part = int(pattern.split(":")[1])
                    # Create the date for the current month
                    try:
                        target_d = from_dt.replace(day=day_part)
                        if target_d <= from_dt:
                            # Move to next month
                            # A simple way to add a month is to add 32 days to the 1st of the current month
                            next_month_d = (from_dt.replace(day=1) + timedelta(days=32)).replace(day=day_part)
                            return next_month_d
                        return target_d
                    except ValueError:
                        # Day is out of range for the month, simple fallback
                        pass
            except ValueError:
                pass
            return from_dt + timedelta(days=30)
            
        # Default: daily
        return from_dt + timedelta(days=1)

    async def _cleanup_old_messages(self) -> None:
        """Prune message history beyond retention limit."""
        async with async_session_factory() as session:
            users = await repo.get_all_users(session)
            for user in users:
                deleted = await repo.delete_old_messages(
                    session,
                    user.id,
                    keep_last=self._settings.memory_max_messages,
                )
                if deleted:
                    logger.info("Cleaned %d old messages for user %d", deleted, user.id)

    async def _check_rescheduling(self) -> None:
        """Find overdue tasks and send reschedule suggestions."""
        if not self._notifier or not self._rescheduler:
            return
            
        async with async_session_factory() as session:
            users = await repo.get_all_users(session)
            for user in users:
                suggestions = await self._rescheduler.check_and_suggest(session, user.id)
                for sugg in suggestions:
                    msg = (
                        f"⏳ <b>Overdue:</b> {sugg.task_title}\n"
                        f"💡 Recommend rescheduling to <b>{sugg.suggested_time.strftime('%H:%M')} "
                        f"({sugg.suggested_time.date()})</b>\n"
                        f"<i>Reason: {sugg.reason}</i>"
                    )
                    
                    try:
                        from app.transport.telegram.formatter import get_reschedule_keyboard
                        if hasattr(self._notifier, "send_with_keyboard"):
                            await self._notifier.send_with_keyboard(
                                user.id, 
                                msg, 
                                get_reschedule_keyboard(str(sugg.task_id), sugg.suggested_time.isoformat())
                            )
                        else:
                            await self._notifier.send(user.id, msg)
                    except Exception as exc:
                        logger.error("Failed to send reschedule suggestion for task %s: %s", sugg.task_id, exc)

    async def _run_nudges(self) -> None:
        """Execute NudgeService to send accountability check-ins."""
        if not self._notifier:
            return
            
        from app.services.nudge import NudgeService
        try:
            # Reusing the telegram bot from notifier
            # Assuming notifier wraps aiogram.Bot or exposes it
            nudge = NudgeService(self._notifier.bot)
            await nudge.run_nudge_check()
        except Exception as e:
            logger.error("Error in nudge check: %s", e)
