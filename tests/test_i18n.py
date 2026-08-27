from app.utils.i18n import get_text
from app.services.priority import _URGENCY_KEYWORDS

def test_i18n_get_text():
    assert "Привет" in get_text("greeting", "ru")
    assert "Hello" in get_text("greeting", "en")
    
    # Test fallback
    assert "Привет" in get_text("greeting", "unknown_lang")
    
    # Test formatting
    res = get_text("nudge_message", "ru", task_title="My Task")
    assert "My Task" in res

def test_urgency_keywords():
    assert "срочно" in _URGENCY_KEYWORDS
    assert "важно" in _URGENCY_KEYWORDS
    assert "urgent" in _URGENCY_KEYWORDS
