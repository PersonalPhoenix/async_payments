import asyncio
import logging
import random
from src.domain.enum.payment_enums import PaymentStatusEnum
from src.domain.ports.payment_gateway import PaymentGateway

logger = logging.getLogger("gateway.emulator")


class EmulatorPaymentGateway(PaymentGateway):
    """Emulates external payment gateway processing (2-5s delay, 90% success)."""

    async def process_payment(self, amount: float, currency: str) -> PaymentStatusEnum:
        processing_delay = random.uniform(2.0, 5.0)
        logger.info(f"Gateway: Emulating processing for {processing_delay:.2f} seconds...")
        await asyncio.sleep(processing_delay)

        is_success = random.random() < 0.90
        result = PaymentStatusEnum.SUCCEEDED if is_success else PaymentStatusEnum.FAILED
        logger.info(f"Gateway: Emulation result -> {result.value}")
        return result
