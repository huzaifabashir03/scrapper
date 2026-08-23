from math import ceil
from secrets import compare_digest

import httpx
from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import Job
from app.db.session import get_db
from app.schemas.job import JobResponse, PaginatedJobResponse
from app.services.pipeline import run_scraping_pipeline

router = APIRouter(prefix="/api/v1")


def _job_filters(search: str | None, tag: str | None) -> list[object]:
    filters: list[object] = []
    if search:
        term = f"%{search}%"
        filters.append(
            or_(
                Job.title.ilike(term),
                Job.company.ilike(term),
                Job.description.ilike(term),
                Job.link.ilike(term),
            )
        )
    if tag:
        filters.append(Job.tags.any(tag))
    return filters


@router.get("/jobs", response_model=PaginatedJobResponse)
async def list_jobs(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
    tag: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> PaginatedJobResponse:
    filters = _job_filters(search, tag)
    total = await db.scalar(select(func.count(Job.id)).where(*filters)) or 0
    jobs = (
        await db.scalars(
            select(Job)
            .where(*filters)
            .order_by(Job.scraped_at.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
    ).all()
    return PaginatedJobResponse(
        items=[JobResponse.model_validate(job) for job in jobs],
        total=total,
        page=page,
        size=size,
        pages=ceil(total / size) if total else 0,
    )


async def require_pipeline_key(
    api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> None:
    if (
        not settings.PIPELINE_SECRET_KEY
        or not api_key
        or not compare_digest(api_key, settings.PIPELINE_SECRET_KEY)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid pipeline key",
            headers={"WWW-Authenticate": "ApiKey"},
        )


@router.post("/pipeline/run", dependencies=[Depends(require_pipeline_key)])
async def run_pipeline(
    db: AsyncSession = Depends(get_db),
) -> dict[str, int]:
    return await run_scraping_pipeline(db)


@router.get("/test-telegram", dependencies=[Depends(require_pipeline_key)])
async def test_telegram() -> dict[str, object]:
    if not settings.TELEGRAM_BOT_TOKEN or not settings.TELEGRAM_CHAT_ID:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are required",
        )

    url = (
        "https://api.telegram.org/bot"
        f"{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    )
    payload = {
        "chat_id": settings.TELEGRAM_CHAT_ID,
        "text": "🚀 <b>Job Radar</b>: Telegram credentials verified successfully!",
        "parse_mode": "HTML",
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)
    except httpx.RequestError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Telegram network error: {type(error).__name__}",
        ) from error

    try:
        body = response.json()
    except ValueError:
        body = response.text
    return {"status_code": response.status_code, "body": body}