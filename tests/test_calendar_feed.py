import uuid
from datetime import datetime, date, time
from app.models.task import TaskORM, TaskStatus
from app.services.calendar import generate_ical_feed

def test_generate_ical_feed():
    task1 = TaskORM(
        id=uuid.uuid4(),
        title="My Task",
        details="Desc",
        status=TaskStatus.CREATED,
        fixed_time_date=date(2026, 1, 1),
        fixed_time_time=time(12, 0)
    )
    task1.created_at = datetime.now()
    
    task2 = TaskORM(
        id=uuid.uuid4(),
        title="My All Day Task",
        details="Desc",
        status=TaskStatus.COMPLETED,
        deadline_date=date(2026, 1, 2)
    )
    task2.created_at = datetime.now()
    
    feed = generate_ical_feed([task1, task2], "Europe/Kyiv")
    
    assert "BEGIN:VCALENDAR" in feed
    assert "END:VCALENDAR" in feed
    assert "SUMMARY:My Task" in feed
    assert "SUMMARY:My All Day Task" in feed
    assert "BEGIN:VALARM" in feed
    assert "STATUS:COMPLETED" in feed
