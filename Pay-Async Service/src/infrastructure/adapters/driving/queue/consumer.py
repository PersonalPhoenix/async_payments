import asyncio
import logging
import random
import httpx
from faststream import FastStream
from faststream.rabbit import RabbitBroker, RabbitQueue, RabbitExchange, ExchangeType
from faststream.exceptions import NackMessage
from faststream.rabbit.schemas.queue import ClassicQueueArgs

from src.infrastructure.configs import get_app_config
from src.infrastructure.adapters.driving.api.dependencies.db import write_session_maker
from src.infrastructure.adapters.driven.persistence.sqlalchemy_payment_repo import SqlAlchemyPaymentRepository
from src.infrastructure.adapters.driven.clock.system_clock import SystemClock
from src.domain.enum.payment_enums import PaymentStatusEnum

logger = logging.getLogger("queue.consumer")
config = get_app_config()
clock = SystemClock()

broker = RabbitBroker(
    config.RABBITMQ_URL,
    max_consumers=1
)
app = FastStream(broker)

# Direct Exchange + DLX/DLQ
dlx = RabbitExchange("payments_dlx", type=ExchangeType.DIRECT, auto_delete=False, durable=True)
dlq = RabbitQueue("payments.dlq", auto_delete=False, durable=True, routing_key="payment.failed")

main_exchange = RabbitExchange("payments_exchange", type=ExchangeType.DIRECT, auto_delete=False, durable=True)
queue_arguments: ClassicQueueArgs = {
    "x-dead-letter-exchange": "payments_dlx",
    "x-dead-letter-routing-key": "payment.failed",
}

main_queue = RabbitQueue(
    name="payments.new",
    auto_delete=False,
    durable=True,
    routing_key="payment.created",
    arguments=queue_arguments
)


async def send_webhook_with_retry(client: httpx.AsyncClient, url: str, payload: dict) -> None:
    """Delivers webhook with exponential backoff (max 3 attempts)."""
    max_attempts = 3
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


@broker.subscriber(queue=main_queue, exchange=main_exchange)
async def handle_new_payment(data: dict) -> None:
    """Consumer handler to process new payments from payments.new queue."""
    payment_id = data.get("payment_id")
    if not payment_id:
        logger.error("Consumer: Received message without payment_id. Rejecting to DLQ.")
        raise NackMessage(requeue=False)

    logger.info(f"Consumer: Processing payment ID={payment_id}")

    try:
        # Emulate payment gateway processing (2-5 seconds, 90% success, 10% failure)
        processing_delay = random.uniform(2.0, 5.0)
        logger.info(f"Consumer: Emulating payment processing for {processing_delay:.2f} seconds...")
        await asyncio.sleep(processing_delay)

        is_success = random.random() < 0.90
        new_status = PaymentStatusEnum.SUCCEEDED if is_success else PaymentStatusEnum.FAILED
        logger.info(f"Consumer: Emulation result for {payment_id} -> {new_status.value}")

        webhook_url = None
        webhook_payload = None

        # Update payment status in database using domain methods
        async with write_session_maker() as session:
            repo = SqlAlchemyPaymentRepository(session)
            payment = await repo.get(payment_id)
            if not payment:
                logger.error(f"Consumer: Payment {payment_id} not found in DB. Rejecting.")
                raise NackMessage(requeue=False)

            if is_success:
                payment.mark_succeeded(clock=clock)
            else:
                payment.mark_failed(clock=clock)

            await repo.save(payment)
            await session.commit()
            logger.info(f"Consumer: DB status updated to {payment.status.value} for payment {payment_id}")

            webhook_url = payment.webhook_url
            webhook_payload = {
                "payment_id": str(payment.id),
                "status": payment.status.value,
                "amount": float(payment.amount),
                "currency": payment.currency.value,
                "description": payment.description,
                "updated_at": payment.timestamps.updated_at.isoformat(),
                "metadata": payment.metadata
            }

        # Deliver webhook with exponential backoff retries
        if webhook_url:
            async with httpx.AsyncClient() as client:
                await send_webhook_with_retry(client, webhook_url, webhook_payload)

        logger.info(f"Consumer: Successfully finished processing payment {payment_id}")

    except Exception:
        logger.exception(f"Consumer: Failed to process payment {payment_id}. Sending to DLQ.")
        raise NackMessage(requeue=False)
