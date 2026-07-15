from typing import Protocol


class WebhookSender(Protocol):
    """Port for sending webhook notifications."""

    async def send(self, url: str, payload: dict) -> None:
        """Deliver webhook notification to the client."""
        ...
