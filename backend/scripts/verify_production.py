import asyncio
import os
import sys

import httpx
from sqlalchemy import text

from app.core.config import settings
from app.db.session import engine
from app.schemas.job import JobCreate
from app.services.telegram import TelegramService


async def check_database() -> bool:
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        print("database: ok")
        return True
    except Exception as error:
        print(f"database: failed ({type(error).__name__})")
        return False


async def check_health(client: httpx.AsyncClient) -> bool:
    base_url = os.getenv("FASTAPI_URL", "http://localhost:8000").rstrip("/")
    try:
        response = await client.get(f"{base_url}/health")
        print(f"health: HTTP {response.status_code} {response.text}")
        return response.status_code == 200 and response.json().get("status") == "ok"
    except (httpx.HTTPError, ValueError) as error:
        print(f"health: failed ({type(error).__name__})")
        return False


async def check_telegram() -> bool:
    test_job = JobCreate(
        title="Job Radar production verification",
        company="Job Radar",
        link="https://example.com/production-verification",
        description="Telegram integration verification message.",
        source="system-check",
        tags=["verification"],
        job_hash="0" * 64,
    )
    success = await TelegramService().send_job_alert(test_job)
    print(f"telegram: {'ok' if success else 'failed'}")
    return success


async def verify() -> int:
    async with httpx.AsyncClient(timeout=20.0) as client:
        results = await asyncio.gather(
            check_database(),
            check_health(client),
            check_telegram(),
        )
    await engine.dispose()
    return 0 if all(results) else 1


def main() -> None:
    sys.exit(asyncio.run(verify()))


if __name__ == "__main__":
    main()
