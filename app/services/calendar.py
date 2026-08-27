"""iCalendar RFC 5545 feed generation."""

from datetime import datetime, timedelta
from typing import Sequence
from zoneinfo import ZoneInfo
import datetime as dt

from app.models.task import TaskORM, TaskStatus

def generate_ical_feed(tasks: Sequence[TaskORM], timezone_name: str = "Europe/Kyiv") -> str:
    """Generate RFC 5545 iCalendar feed from a list of tasks."""
    tz = ZoneInfo(timezone_name)
    now = datetime.now(tz)
    utc = dt.timezone.utc
    
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//AI Task Planner//RU",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:AI Task Planner",
        f"X-WR-TIMEZONE:{timezone_name}"
    ]
    
    for task in tasks:
        if not task.fixed_time_date and not task.deadline_date:
            continue
            
        lines.append("BEGIN:VEVENT")
        lines.append(f"UID:{task.id}@ai-task-planner.app")
        dtstamp = task.created_at.astimezone(utc).strftime("%Y%m%dT%H%M%SZ") if task.created_at else now.astimezone(utc).strftime("%Y%m%dT%H%M%SZ")
        lines.append(f"DTSTAMP:{dtstamp}")
        
        lines.append(f"SUMMARY:{task.title}")
        if task.details:
            lines.append(f"DESCRIPTION:{task.details.replace('\\n', '\\\\n')}")
            
        lines.append(f"STATUS:{'COMPLETED' if task.status == TaskStatus.COMPLETED else 'CONFIRMED'}")
        
        start_date = task.fixed_time_date or task.deadline_date
        start_time = task.fixed_time_time or task.deadline_time
        
        if start_time:
            dt_start = datetime.combine(start_date, start_time, tzinfo=tz).astimezone(utc)
            lines.append(f"DTSTART:{dt_start.strftime('%Y%m%dT%H%M%SZ')}")
            
            dur = task.estimated_minutes or 30
            dt_end = dt_start + timedelta(minutes=dur)
            lines.append(f"DTEND:{dt_end.strftime('%Y%m%dT%H%M%SZ')}")
        else:
            dt_start_str = start_date.strftime("%Y%m%d")
            dt_end_str = (start_date + timedelta(days=1)).strftime("%Y%m%d")
            lines.append(f"DTSTART;VALUE=DATE:{dt_start_str}")
            lines.append(f"DTEND;VALUE=DATE:{dt_end_str}")
            
        lines.append("BEGIN:VALARM")
        lines.append("ACTION:DISPLAY")
        lines.append("DESCRIPTION:Reminder")
        lines.append("TRIGGER:-PT2H")
        lines.append("END:VALARM")
        
        lines.append("END:VEVENT")
        
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
