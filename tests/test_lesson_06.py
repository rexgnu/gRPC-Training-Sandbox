"""Tests for Lesson 6: Streaming."""
import pytest
import time

from clients.lesson_clients import Lesson6Client
from clients.base import BaseClient
from generated.proto import payment_pb2, payment_pb2_grpc


def test_server_streaming():
    """Test server streaming for payment status."""
    # First create a payment
    payment_client = BaseClient(host="localhost", port=50054)
    try:
        channel = payment_client.connect()
        stub = payment_pb2_grpc.PaymentServiceStub(channel)
        
        payment_response = stub.InitiatePayment(
            payment_pb2.InitiatePaymentRequest(
                from_user_id="user-1",
                to_user_id="user-2",
                amount="100.00",
                currency="USD",
                idempotency_key="test-key-123",
                description="Test payment"
            )
        )
        payment_id = payment_response.payment_id
        
        # Now stream status
        client = Lesson6Client(host="localhost", port=50054)
        updates = []
        for update in client.stream_payment_status(payment_id):
            updates.append(update)
            if update.status == payment_pb2.PAYMENT_STATUS_COMPLETED:
                break
            if len(updates) > 10:  # Safety limit
                break
        
        assert len(updates) > 0
        assert updates[0].payment_id == payment_id
    finally:
        payment_client.close()


def test_client_streaming():
    """Test client streaming for batch credits."""
    client = Lesson6Client(host="localhost", port=50052)
    try:
        credits = [
            (100.0, "ref-1"),
            (200.0, "ref-2"),
            (300.0, "ref-3"),
        ]
        
        response = client.batch_credit(
            user_id="batch-user-123",
            credits=credits,
            currency="USD"
        )
        
        assert response.processed_count == 3
        assert len(response.transaction_ids) == 3
        assert float(response.total_amount) == 600.0
    finally:
        client.close()
