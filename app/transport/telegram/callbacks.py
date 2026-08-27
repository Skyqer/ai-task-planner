"""CallbackData schemas for inline keyboards."""

from aiogram.filters.callback_data import CallbackData


class TaskActionCallback(CallbackData, prefix="task"):
    action: str  # "done", "cancel", "delete"
    task_id: str


class ReminderAckCallback(CallbackData, prefix="remind"):
    reminder_id: str


class VoiceConfirmCallback(CallbackData, prefix="voice"):
    action: str  # "confirm", "reject"
    user_id: int
    msg_id: int


class RecurrenceActionCallback(CallbackData, prefix="recur"):
    action: str  # "cancel"
    recur_id: str


class RescheduleActionCallback(CallbackData, prefix="rs"):
    action: str  # "a" (accept), "d" (dismiss)
    task_id: str  # UUID without dashes (32 chars)
    new_time: str = ""  # compact format: YYYYMMDDTHHMMSS


class NudgeActionCallback(CallbackData, prefix="nudge"):
    action: str  # "done", "prog", "proc"
    task_id: str
