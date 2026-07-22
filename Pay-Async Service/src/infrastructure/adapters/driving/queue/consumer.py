import logging
from uuid import UUID
from faststream import FastStream
from faststream.rabbit import RabbitBroker, RabbitQueue, RabbitExchange, ExchangeType
from faststream.exceptions import NackMessage
from faststream.rabbit.schemas.queue import ClassicQueueArgs

from src.infrastructure.configs import get_app_config
from src.infrastructure.adapters.driving.api.dependencies.db import write_session_maker
from src.infrastructure.adapters.driven.persistence.sqlalchemy_payment_repo import SqlAlchemyPaymentRepository
from src.infrastructure.adapters.driven.persistence.sqlalchemy_uow import SqlAlchemyUnitOfWork
from src.infrastructure.adapters.driven.gateway.emulator_gateway import EmulatorPaymentGateway
from src.infrastructure.adapters.driven.webhook.http_webhook_sender import HttpWebhookSender
from src.infrastructure.adapters.driven.clock.system_clock import SystemClock
from src.application.use_cases.payment_use_cases import ProcessPaymentUseCase
from src.application.exceptions.payment_exceptions import PaymentNotFoundError

logger = logging.getLogger("queue.consumer")
config = get_app_config()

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


@broker.subscriber(queue=main_queue, exchange=main_exchange)
async def handle_new_payment(data: dict) -> None:
    """Consumer handler to process new payments from payments.new queue."""
    payment_id_str = data.get("payment_id")
    if not payment_id_str:
        logger.error("Consumer: Received message without payment_id. Rejecting to DLQ.")
        raise NackMessage(requeue=False)

    try:
        payment_id = UUID(payment_id_str)
    except ValueError:
        logger.error(f"Consumer: Invalid UUID format for payment_id: {payment_id_str}. Rejecting.")
        raise NackMessage(requeue=False)

    logger.info(f"Consumer: Processing payment ID={payment_id}")

    try:
        async with write_session_maker() as session:
            repo = SqlAlchemyPaymentRepository(session)
            uow = SqlAlchemyUnitOfWork(session)
            gateway = EmulatorPaymentGateway()
            webhook_sender = HttpWebhookSender()
            clock = SystemClock()

            use_case = ProcessPaymentUseCase(
                repo=repo,
                gateway=gateway,
                webhook_sender=webhook_sender,
                uow=uow,
                clock=clock
            )

            await use_case.execute(payment_id)

        logger.info(f"Consumer: Successfully finished processing payment {payment_id}")

    except PaymentNotFoundError:
        logger.error(f"Consumer: Payment {payment_id} not found in DB. Rejecting.")
        raise NackMessage(requeue=False)
    except Exception as e:
        logger.exception(f"Consumer: Failed to process payment {payment_id}. Sending to DLQ.")
        raise NackMessage(requeue=False)
