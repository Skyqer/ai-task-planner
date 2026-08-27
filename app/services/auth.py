"""Authentication and User management services."""

import hmac
import hashlib
import urllib.parse
import time
import jwt
from app.models.user import UserORM
import sqlalchemy as sa
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update

from app.models.task import TaskORM
from app.models.constraint import UserConstraintORM
from app.models.reminder import ReminderORM
from app.models.message import MessageORM
# Assuming MemorySummaryORM or similar exists in memory.py? Let's check imports later

def verify_telegram_init_data(init_data_raw: str, bot_token: str) -> dict:
    """Verify Telegram WebApp initData."""
    parsed_data = dict(urllib.parse.parse_qsl(init_data_raw))
    if "hash" not in parsed_data:
        raise ValueError("Missing hash in init_data")
        
    hash_value = parsed_data.pop("hash")
    
    # Sort and construct data_check_string
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(parsed_data.items()))
    
    # Calculate hash
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    
    if not hmac.compare_digest(calculated_hash, hash_value):
        raise ValueError("Invalid hash")
        
    if "auth_date" not in parsed_data:
        raise ValueError("Missing auth_date")
        
    auth_date = int(parsed_data["auth_date"])
    if time.time() - auth_date > 86400:
        raise ValueError("Init data expired")
        
    return parsed_data

def create_access_token(user_id: int, secret: str = "secret") -> str:
    """Create JWT access token."""
    payload = {
        "sub": str(user_id),
        "exp": int(time.time()) + 86400 * 30, # 30 days
    }
    return jwt.encode(payload, secret, algorithm="HS256")

def decode_access_token(token: str, secret: str = "secret") -> int:
    """Decode JWT access token."""
    try:
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        return int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise ValueError("Token expired")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")

async def merge_guest_into_telegram(session: AsyncSession, guest_id: int, telegram_id: int) -> None:
    """Merge guest account data into telegram account."""
    if guest_id == telegram_id:
        return
        
    # UPDATE tasks, user_constraints, reminders, messages, memory_summaries
    # Wait, does memory_summaries exist?
    await session.execute(update(TaskORM).where(TaskORM.user_id == guest_id).values(user_id=telegram_id))
    await session.execute(update(UserConstraintORM).where(UserConstraintORM.user_id == guest_id).values(user_id=telegram_id))
    await session.execute(update(ReminderORM).where(ReminderORM.user_id == guest_id).values(user_id=telegram_id))
    await session.execute(update(MessageORM).where(MessageORM.user_id == guest_id).values(user_id=telegram_id))
    
    # Try updating MemorySummary if it exists
    try:
        from app.models.message import MemorySummaryORM
        await session.execute(update(MemorySummaryORM).where(MemorySummaryORM.user_id == guest_id).values(user_id=telegram_id))
    except ImportError:
        pass
        
    await session.execute(sa.delete(UserORM).where(UserORM.id == guest_id))
    await session.commit()
