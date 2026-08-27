import pytest
from app.config import settings
settings.telegram_bot_token = "test_token1234567890123456789012"
import httpx
from app.main import app

@pytest.mark.asyncio
async def test_api_calendar_feed():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        # Non-existent calendar should return 404
        response = await client.get("/api/v1/calendar/invalidtoken/feed.ics")
        assert response.status_code == 404
        
@pytest.mark.asyncio
async def test_api_guest_auth():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/v1/auth/guest")
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "guest_token" in data
        
        token = data["access_token"]
        
        # Test me
        response2 = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert response2.status_code == 200
        user_data = response2.json()
        assert user_data["is_guest"] is True
