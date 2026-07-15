import asyncio
import logging
import httpx
from src.domain.ports.webhook_sender import WebhookSender

logger = logging.getLogger("webhook.sender")


class HttpWebhookSender(WebhookSender):
    """Delivers webhook notifications with exponential backoff retry logic."""

    async def send(self, url: str, payload: dict) -> None:
        max_attempts = 3
        async with httpx.AsyncClient() as client:
            for attempt in range(1, max_attempts + 1):
                try:
                    logger.info(f"Webhook: Sending notification to {url} (attempt {attempt}/{max_attempts})")
                    response = await client.post(url, json=payload, timeout=5.0)
                    response.raise_for_status()
                    logger.info(f"Webhook: Successfully delivered to {url}")
                    return
                except (httpx.HTTPStatusError, httpx.RequestError) as e:
                    logger.warning(f"Webhook: Attempt {attempt} failed for {url}: {e}")
                    if attempt == max_attempts:
                        raise
                    backoff = 2 ** attempt
                    await asyncio.sleep(backoff)
