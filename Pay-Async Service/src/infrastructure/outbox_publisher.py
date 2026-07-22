import asyncio
import logging
from sqlalchemy import select

from faststream.rabbit import RabbitBroker
from src.infrastructure.configs import get_app_config
from src.infrastructure.adapters.driving.api.dependencies.db import write_session_maker
from src.infrastructure.adapters.driven.persistence.models import OutboxModel
from src.domain.enum.outbox_enums import OutboxStatusEnum

logger = logging.getLogger("outbox.publisher")
config = get_app_config()
broker = RabbitBroker(config.RABBITMQ_URL)


async def publish_pending_events() -> None:
    """Fetches PENDING events from outbox table and publishes them to RabbitMQ."""
    async with write_session_maker() as session:
        stmt = (
            select(OutboxModel)
            .where(OutboxModel.status == OutboxStatusEnum.PENDING)
            .order_by(OutboxModel.created_at.asc())
            .limit(100)
        )
        result = await session.execute(stmt)
        events = result.scalars().all()

        if not events:
            return

        logger.info(f"Outbox: Found {len(events)} pending events to publish.")

        for event in events:
            try:
                logger.info(f"Outbox: Publishing event {event.id} (type: {event.event_type})")
                
                # Publish to RabbitMQ using Direct Exchange with persistent delivery_mode=2
                await broker.publish(
                    message=event.payload,
                    exchange="payments_exchange",
                    routing_key="payment.created",
                    persist=True
                )
                
                event.status = OutboxStatusEnum.PROCESSED
                logger.info(f"Outbox: Event {event.id} successfully published.")
            except Exception as e:
                logger.error(f"Outbox: Failed to publish event {event.id}: {e}")

        await session.commit()


async def start_outbox_publisher() -> None:
    """Infinite loop background task for Outbox pattern relay."""
    logger.info("Outbox: Starting background publisher loop...")
    while True:
        try:
            await publish_pending_events()
        except Exception as e:
            logger.error(f"Outbox: Error in publisher loop: {e}")
        await asyncio.sleep(1.0)
