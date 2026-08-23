import asyncio
import sys
from collections.abc import Callable

import httpx

from app.core.config import settings

TEST_MESSAGE = "🚀 <b>Job Radar</b>: Telegram credentials verified successfully!"


async def test_telegram(
    client_factory: Callable[[], httpx.AsyncClient] | None = None,
) -> int:
    """Send a Telegram verification message and print a safe diagnostic."""
    token = settings.TELEGRAM_BOT_TOKEN
    chat_id = settings.TELEGRAM_CHAT_ID
    if not token or not chat_id:
        print("Telegram test failed: TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are required")
        return 1

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": TEST_MESSAGE,
        "parse_mode": "HTML",
    }

    try:
        if client_factory is None:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload)
        else:
            async with client_factory() as client:
                response = await client.post(url, json=payload)
    except httpx.TimeoutException as error:
        print(
            "Telegram test failed: request timed out "
            f"({type(error).__name__}). Check outbound HTTPS access."
        )
        return 1
    except httpx.RequestError as error:
        print(
            "Telegram test failed: network error "
            f"({type(error).__name__}) while connecting to api.telegram.org."
        )
        print("Check your internet connection, proxy, firewall, or DNS settings.")
        return 1

    print(f"Telegram HTTP status: {response.status_code}")
    print(f"Telegram response body: {response.text}")
    try:
        telegram_ok = response.json().get("ok") is True
    except ValueError:
        telegram_ok = False
    return 0 if response.is_success and telegram_ok else 1


def main() -> None:
    sys.exit(asyncio.run(test_telegram()))


if __name__ == "__main__":
    main()
