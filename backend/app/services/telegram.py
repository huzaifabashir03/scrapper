import logging
from html import escape

import httpx

from app.core.config import settings
from app.schemas.job import JobCreate

logger = logging.getLogger(__name__)


class TelegramService:
    API_URL = "https://api.telegram.org/bot{token}/sendMessage"

    def __init__(
        self,
        token: str | None = None,
        chat_id: str | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.token = settings.TELEGRAM_BOT_TOKEN if token is None else token
        self.chat_id = settings.TELEGRAM_CHAT_ID if chat_id is None else chat_id
        self.client = client

    async def send_job_alert(self, job: JobCreate) -> bool:
        if not self.token or not self.chat_id:
            logger.error("Telegram alert skipped: credentials are not configured")
            return False

        payload = {
            "chat_id": self.chat_id,
            "text": self.format_job_alert(job),
            "parse_mode": "HTML",
            "disable_web_page_preview": False,
        }
        url = self.API_URL.format(token=self.token)

        try:
            if self.client is None:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(url, json=payload)
            else:
                response = await self.client.post(url, json=payload)
            response.raise_for_status()
            return bool(response.json().get("ok"))
        except (httpx.HTTPError, ValueError) as error:
            logger.error("Telegram alert failed: %s", type(error).__name__)
            return False

    @staticmethod
    def format_job_alert(job: JobCreate) -> str:
        tags = ", ".join(escape(tag) for tag in (job.tags or [])) or "None"
        company = escape(job.company or "Unknown")
        title = escape(job.title)
        source = escape(job.source)
        link = escape(job.link, quote=True)
        return (
            f"<b>{title}</b>\n"
            f"<b>Company:</b> {company}\n"
            f"<b>Source:</b> {source}\n"
            f"<b>Tags:</b> {tags}\n"
            f'<a href="{link}">View job</a>'
        )