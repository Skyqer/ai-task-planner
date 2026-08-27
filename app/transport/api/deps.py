"""FastAPI dependencies."""

from fastapi import Depends, HTTPException, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.engine import get_session
from app.models.user import UserORM
from app.config import settings
from app.services.auth import decode_access_token

async def get_current_user(
    authorization: str | None = Header(None),
    session: AsyncSession = Depends(get_session)
) -> UserORM:
    """Dependency to get the current user from the Authorization header."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    token = authorization.split(" ")[1]
    try:
        user_id = decode_access_token(token, settings.telegram_bot_token)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
        
    result = await session.execute(select(UserORM).where(UserORM.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
        
    return user

def get_planner(request: Request):
    """Dependency to get the CorePlanner from app state."""
    # We set planner in main.py but wait, we need a way to get it
    return request.app.state.planner if hasattr(request.app.state, "planner") else None

def get_voice(request: Request):
    """Dependency to get the VoiceTranscriptionService from app state."""
    return request.app.state.voice if hasattr(request.app.state, "voice") else None

def get_timeline(request: Request):
    """Dependency to get the TimelineEngine from app state."""
    return request.app.state.timeline if hasattr(request.app.state, "timeline") else None
