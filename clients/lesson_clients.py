"""Lesson-specific client implementations."""
import time
import uuid
from typing import Iterator, Optional

import grpc

from clients.base import BaseClient

try:
    from generated.proto import (
        fx_pb2,
        fx_pb2_grpc,
        payment_pb2,
        payment_pb2_grpc,
        user_pb2,
        user_pb2_grpc,
        wallet_pb2,
        wallet_pb2_grpc,
    )
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from generated.proto import (
        fx_pb2,
        fx_pb2_grpc,
        payment_pb2,
        payment_pb2_grpc,
        user_pb2,
        user_pb2_grpc,
        wallet_pb2,
        wallet_pb2_grpc,
    )


class Lesson1Client(BaseClient):
    """Client for Lesson 1: Hello gRPC."""

    def create_user(self, email: str, name: str) -> user_pb2.User:
        """Create a user."""
        channel = self.connect()
        stub = user_pb2_grpc.UserServiceStub(channel)
        request = user_pb2.CreateUserRequest(email=email, name=name)
        response = stub.CreateUser(request)
        return response.user

    def get_user(self, user_id: str) -> user_pb2.User:
        """Get a user."""
        channel = self.connect()
        stub = user_pb2_grpc.UserServiceStub(channel)
        request = user_pb2.GetUserRequest(user_id=user_id)
        response = stub.GetUser(request)
        return response.user


class Lesson3Client(BaseClient):
    """Client for Lesson 3: Deadlines & Cancellation."""

    def create_user_with_deadline(
        self, email: str, name: str, timeout_seconds: float = 5.0
    ) -> user_pb2.User:
        """Create a user with a deadline."""
        channel = self.connect()
        stub = user_pb2_grpc.UserServiceStub(channel)
        request = user_pb2.CreateUserRequest(email=email, name=name)

        # Set deadline
        deadline = time.time() + timeout_seconds
        response = stub.CreateUser(request, timeout=timeout_seconds)
        return response.user


class Lesson5Client(BaseClient):
    """Client for Lesson 5: Metadata."""

    def create_user_with_metadata(
        self,
        email: str,
        name: str,
        request_id: Optional[str] = None,
        auth_token: Optional[str] = None,
    ) -> user_pb2.User:
        """Create a user with metadata."""
        channel = self.connect()
        stub = user_pb2_grpc.UserServiceStub(channel)
        request = user_pb2.CreateUserRequest(email=email, name=name)

        metadata = []
        if request_id:
            metadata.append(("request-id", request_id))
        if auth_token:
            metadata.append(("authorization", f"Bearer {auth_token}"))

        response = stub.CreateUser(request, metadata=metadata)
        return response.user


class Lesson6Client(BaseClient):
    """Client for Lesson 6: Streaming."""

    def __init__(self, host: str = "localhost", port: int = 50054):
        super().__init__(host, port)

    def stream_payment_status(
        self, payment_id: str
    ) -> Iterator[payment_pb2.PaymentStatusUpdate]:
        """Stream payment status updates."""
        channel = self.connect()
        stub = payment_pb2_grpc.PaymentServiceStub(channel)
        request = payment_pb2.StreamPaymentStatusRequest(payment_id=payment_id)
        for update in stub.StreamPaymentStatus(request):
            yield update

    def batch_credit(
        self, user_id: str, credits: list, currency: str = "USD"
    ) -> wallet_pb2.BatchCreditResponse:
        """Send batch credit requests via client streaming."""
        channel = self.connect()
        stub = wallet_pb2_grpc.WalletServiceStub(channel)

        def request_generator():
            for amount, reference in credits:
                yield wallet_pb2.CreditRequest(
                    user_id=user_id,
                    amount=str(amount),
                    currency=currency,
                    reference=reference,
                )

        response = stub.BatchCredit(request_generator())
        return response


class Lesson9Client(BaseClient):
    """Client for Lesson 9: Retries & Idempotency."""

    def __init__(self, host: str = "localhost", port: int = 50054):
        super().__init__(host, port)

    def initiate_payment_with_retry(
        self,
        from_user_id: str,
        to_user_id: str,
        amount: str,
        currency: str,
        description: str,
        max_retries: int = 3,
    ) -> payment_pb2.InitiatePaymentResponse:
        """Initiate payment with retry logic."""
        channel = self.connect()
        stub = payment_pb2_grpc.PaymentServiceStub(channel)

        # Generate idempotency key
        idempotency_key = str(uuid.uuid4())

        request = payment_pb2.InitiatePaymentRequest(
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            amount=amount,
            currency=currency,
            idempotency_key=idempotency_key,
            description=description,
        )

        for attempt in range(max_retries):
            try:
                response = stub.InitiatePayment(request)
                return response
            except grpc.RpcError as e:
                if e.code() == grpc.StatusCode.UNAVAILABLE and attempt < max_retries - 1:
                    time.sleep(0.5 * (attempt + 1))  # Exponential backoff
                    continue
                raise

        raise Exception("Max retries exceeded")


class Lesson12Client(BaseClient):
    """Client for Lesson 12: Performance."""

    def create_users_concurrent(
        self, users: list, max_workers: int = 10
    ) -> list:
        """Create multiple users concurrently."""
        import concurrent.futures

        channel = self.connect()
        stub = user_pb2_grpc.UserServiceStub(channel)

        def create_user(user_data):
            email, name = user_data
            request = user_pb2.CreateUserRequest(email=email, name=name)
            response = stub.CreateUser(request)
            return response.user

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=max_workers
        ) as executor:
            futures_list = [
                executor.submit(create_user, user_data) for user_data in users
            ]
            results = [future.result() for future in futures_list]

        return results
