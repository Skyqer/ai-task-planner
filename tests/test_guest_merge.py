import pytest
import uuid
from datetime import datetime
from sqlalchemy import select
from app.db.engine import async_session_factory
from app.models.user import UserORM
from app.models.task import TaskORM
from app.services.auth import merge_guest_into_telegram

@pytest.mark.asyncio
async def test_merge_guest_into_telegram():
    async with async_session_factory() as session:
        # Create guest
        guest = UserORM(id=-abs(hash(str(uuid.uuid4()))) % 1000000000, created_at=datetime.utcnow(), is_guest=True, guest_token=str(uuid.uuid4()), calendar_token=str(uuid.uuid4()))
        session.add(guest)
        
        # Create user
        user = UserORM(id=abs(hash(str(uuid.uuid4()))) % 1000000000, created_at=datetime.utcnow(), is_guest=False, guest_token=None, calendar_token=str(uuid.uuid4()))
        session.add(user)
        await session.commit()
        
        # Add task to guest
        task = TaskORM(id=uuid.uuid4(), created_at=datetime.utcnow(), user_id=guest.id, title="Guest Task", priority=3)
        session.add(task)
        await session.commit()
        
        # Merge
        await merge_guest_into_telegram(session, guest.id, user.id)
        
        # Check tasks moved
        result = await session.execute(select(TaskORM).where(TaskORM.id == task.id))
        merged_task = result.scalar_one_or_none()
        assert merged_task is not None
        assert merged_task.user_id == user.id
        
        # Check guest deleted
        result = await session.execute(select(UserORM).where(UserORM.id == guest.id))
        deleted_guest = result.scalar_one_or_none()
        assert deleted_guest is None
