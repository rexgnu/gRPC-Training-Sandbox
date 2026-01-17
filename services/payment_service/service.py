"""PaymentService business logic."""
import time
import uuid
from typing import Dict, Optional

from generated.proto import payment_pb2


class PaymentService:
    """In-memory payment service implementation."""

    def __init__(self):
        self._payments: Dict[str, payment_pb2.Payment] = {}
        self._idempotency_keys: Dict[str, str] = {}  # key -> payment_id

    def initiate_payment(
        self,
        from_user_id: str,
        to_user_id: str,
        amount: str,
        currency: str,
        idempotency_key: Optional[str],
        description: str,
    ) -> payment_pb2.Payment:
        """Initiate a new payment."""
        # Check idempotency
        if idempotency_key:
            existing_payment_id = self._idempotency_keys.get(idempotency_key)
            if existing_payment_id:
                return self._payments[existing_payment_id]

        payment_id = str(uuid.uuid4())
        now = int(time.time())

        payment = payment_pb2.Payment(
            payment_id=payment_id,
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            amount=amount,
            currency=currency,
            status=payment_pb2.PAYMENT_STATUS_PENDING,
            description=description,
            created_at=now,
            updated_at=now,
        )

        self._payments[payment_id] = payment
        if idempotency_key:
            self._idempotency_keys[idempotency_key] = payment_id

        # Simulate async processing - update status after a delay
        # In a real system, this would be handled by a background worker
        self._simulate_processing(payment_id)

        return payment

    def get_payment(self, payment_id: str) -> Optional[payment_pb2.Payment]:
        """Get a payment by ID."""
        return self._payments.get(payment_id)

    def _simulate_processing(self, payment_id: str):
        """Simulate payment processing (updates status over time)."""
        import threading

        def update_status():
            time.sleep(1)
            if payment_id in self._payments:
                payment = self._payments[payment_id]
                payment.status = payment_pb2.PAYMENT_STATUS_PROCESSING
                payment.updated_at = int(time.time())
            time.sleep(1)
            if payment_id in self._payments:
                payment = self._payments[payment_id]
                payment.status = payment_pb2.PAYMENT_STATUS_COMPLETED
                payment.updated_at = int(time.time())

        thread = threading.Thread(target=update_status, daemon=True)
        thread.start()
