"""Internationalization and localization module."""

import logging

logger = logging.getLogger(__name__)

# System messages and bot replies
_MESSAGES = {
    "ru": {
        "greeting": "👋 Привет! Я твой AI Task Planner.\n\nДавай начнем планировать.",
        "task_added": "✅ Задача добавлена!",
        "lang_changed": "🇷🇺 Язык изменен на Русский.",
        "unauthorized": "❌ Ошибка авторизации. Пожалуйста, перезапустите приложение.",
        "error_generic": "😔 Произошла ошибка. Попробуйте позже.",
        "nudge_message": "🛡️ Фокус-контроль: как успехи с задачей «{task_title}»?",
        "nudge_done": "🎉 Отлично! Так держать!",
        "nudge_progress": "💪 Поднажмем! Ты сможешь!",
        "nudge_procrastinate": "😅 Ну давай, соберись! Разбей задачу на части.",
        "btn_done": "✅ Выполнено",
        "btn_progress": "⏳ В процессе",
        "btn_procrastinate": "☕ Прокрастинирую",
    },
    "en": {
        "greeting": "👋 Hello! I am your AI Task Planner.\n\nLet's start planning.",
        "task_added": "✅ Task added!",
        "lang_changed": "🇬🇧 Language changed to English.",
        "unauthorized": "❌ Authorization error. Please restart the application.",
        "error_generic": "😔 An error occurred. Please try again later.",
        "nudge_message": "🛡️ Focus Guard: how is it going with «{task_title}»?",
        "nudge_done": "🎉 Great job! Keep it up!",
        "nudge_progress": "💪 Push harder! You can do it!",
        "nudge_procrastinate": "😅 Come on, focus! Break it down.",
        "btn_done": "✅ Done",
        "btn_progress": "⏳ In Progress",
        "btn_procrastinate": "☕ Procrastinating",
    }
}

def get_text(key: str, lang: str = "ru", **kwargs) -> str:
    """Get localized text by key."""
    lang = lang if lang in _MESSAGES else "ru"
    text = _MESSAGES[lang].get(key, key)
    try:
        return text.format(**kwargs)
    except KeyError as e:
        logger.error(f"Missing format argument '{e}' for translation key '{key}'")
        return text
