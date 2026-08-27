"""User ORM model for per-user settings."""

from datetime import datetime, time

import sqlalchemy
import secrets
from sqlalchemy import BigInteger, DateTime, String, Time
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class UserORM(Base):
    """User preferences and settings."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[str | None] = mapped_column(String(255), nullable=True)
    timezone: Mapped[str] = mapped_column(String(50), default="Europe/Kyiv")
    weather_city: Mapped[str] = mapped_column(String(100), default="Uzhhorod")
    morning_brief_time: Mapped[time] = mapped_column(
        Time, default=time(8, 0)
    )
    energy_profile: Mapped[dict | None] = mapped_column(
        type_=sqlalchemy.JSON, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow, server_default=sqlalchemy.func.now(),
    )
    is_guest: Mapped[bool] = mapped_column(sqlalchemy.Boolean, default=False, nullable=False)
    guest_token: Mapped[str | None] = mapped_column(String(64), nullable=True, unique=True, index=True)
    calendar_token: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, default=lambda: secrets.token_urlsafe(32))
    language: Mapped[str] = mapped_column(String(5), default="ru", nullable=False)
    nudge_enabled: Mapped[bool] = mapped_column(sqlalchemy.Boolean, default=True, nullable=False)
    nudge_frequency: Mapped[int] = mapped_column(sqlalchemy.Integer, default=3, nullable=False)
    last_nudge_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
