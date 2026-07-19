import asyncio
import logging
import httpx
from src.domain.ports.webhook_sender import WebhookSender

logger = logging.getLogger("webhook.sender")


MAX_ATTEMPTS = 3
WEBHOOK_TIMEOUT = 5.0
BACKOFF_BASE = 2


class HttpWebhookSender(WebhookSender):
    """Delivers webhook notifications with exponential backoff retry logic."""

    async def send(self, url: str, payload: dict) -> None:
        async with httpx.AsyncClient() as client:
            for attempt in range(1, MAX_ATTEMPTS + 1):
                try:
                    logger.info(f"Webhook: Sending notification to {url} (attempt {attempt}/{MAX_ATTEMPTS})")
                    response = await client.post(url, json=payload, timeout=WEBHOOK_TIMEOUT)
                    response.raise_for_status()
                    logger.info(f"Webhook: Successfully delivered to {url}")
                    return
                except (httpx.HTTPStatusError, httpx.RequestError) as e:
                    logger.warning(f"Webhook: Attempt {attempt} failed for {url}: {e}")
                    if attempt == MAX_ATTEMPTS:
                        raise
                    backoff = BACKOFF_BASE ** attempt
                    await asyncio.sleep(backoff)
