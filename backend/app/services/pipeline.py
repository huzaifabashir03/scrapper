import logging
from urllib.parse import urlparse

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import Job
from app.schemas.job import JobCreate
from app.scrapers.rss_scraper import RSSScraper
from app.services.telegram import TelegramService

logger = logging.getLogger(__name__)


async def run_scraping_pipeline(db: AsyncSession) -> dict[str, int]:
    fetched = 0
    inserted = 0
    alerts_sent = 0
    scraper = RSSScraper()
    telegram = TelegramService()

    for feed_url in settings.RSS_FEEDS:
        source_name = urlparse(feed_url).netloc or feed_url
        try:
            jobs = await scraper.fetch_and_parse(feed_url, source_name)
        except Exception:
            logger.exception("RSS feed failed: %s", feed_url)
            continue
        fetched += len(jobs)

        for job_data in jobs:
            existing = await db.scalar(
                select(Job.id).where(Job.job_hash == job_data.job_hash)
            )
            if existing is not None:
                continue

            db.add(Job(**job_data.model_dump()))
            try:
                await db.commit()
            except IntegrityError:
                await db.rollback()
                continue

            inserted += 1
            if await telegram.send_job_alert(job_data):
                alerts_sent += 1

    return {
        "fetched": fetched,
        "inserted": inserted,
        "alerts_sent": alerts_sent,
    }