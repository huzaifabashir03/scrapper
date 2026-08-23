import hashlib
import re
from collections.abc import Sequence

import httpx
from bs4 import BeautifulSoup

from app.schemas.job import JobCreate


class RSSScraper:
    USER_AGENT = "ScrapperBot/1.0 (+https://localhost)"
    KEYWORDS: Sequence[str] = ("React", "Python", "Remote", "Node")

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self.client = client

    async def fetch_and_parse(
        self, feed_url: str, source_name: str
    ) -> list[JobCreate]:
        headers = {"User-Agent": self.USER_AGENT, "Accept": "application/rss+xml, application/xml"}
        if self.client is None:
            async with httpx.AsyncClient(headers=headers, timeout=30.0) as client:
                response = await client.get(feed_url)
        else:
            response = await self.client.get(feed_url, headers=headers)

        response.raise_for_status()
        soup = BeautifulSoup(response.text, "xml")
        jobs: list[JobCreate] = []

        for item in soup.find_all("item"):
            title = self._item_text(item, "title")
            link = self._item_text(item, "link")
            if not title or not link:
                continue

            raw_description = self._item_text(item, "description")
            description = BeautifulSoup(raw_description, "lxml").get_text(
                " ", strip=True
            )
            searchable_text = f"{title} {description}"
            tags = [
                keyword
                for keyword in self.KEYWORDS
                if re.search(rf"\b{re.escape(keyword)}\b", searchable_text, re.IGNORECASE)
            ]

            jobs.append(
                JobCreate(
                    title=title,
                    link=link,
                    description=description or None,
                    source=source_name,
                    tags=tags or None,
                    job_hash=hashlib.sha256(link.encode("utf-8")).hexdigest(),
                )
            )

        return jobs

    @staticmethod
    def _item_text(item: BeautifulSoup, tag_name: str) -> str:
        tag = item.find(tag_name)
        return tag.get_text(" ", strip=True) if tag else ""