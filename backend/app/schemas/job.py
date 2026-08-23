from datetime import datetime

from pydantic import BaseModel, ConfigDict


class JobBase(BaseModel):
    title: str
    company: str | None = None
    link: str
    description: str | None = None
    source: str
    tags: list[str] | None = None


class JobCreate(JobBase):
    job_hash: str


class JobResponse(JobBase):
    id: int
    job_hash: str
    scraped_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedJobResponse(BaseModel):
    items: list[JobResponse]
    total: int
    page: int
    size: int
    pages: int