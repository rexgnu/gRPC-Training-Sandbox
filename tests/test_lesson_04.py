"""Tests for Lesson 4: Error Handling."""
import pytest
import grpc

from clients.lesson_clients import Lesson1Client
from clients.base import BaseClient
from generated.proto import wallet_pb2, wallet_pb2_grpc


def test_not_found_error():
    """Test that NOT_FOUND error is returned for missing user."""
    client = Lesson1Client(host="localhost", port=50051)
    try:
        with pytest.raises(grpc.RpcError) as exc_info:
            client.get_user("nonexistent-user-id")
        assert exc_info.value.code() == grpc.StatusCode.NOT_FOUND
        assert "not found" in exc_info.value.details().lower()
    finally:
        client.close()


def test_invalid_argument_error():
    """Test that INVALID_ARGUMENT error is returned for invalid wallet operations."""
    client = BaseClient(host="localhost", port=50052)
    try:
        channel = client.connect()
        stub = wallet_pb2_grpc.WalletServiceStub(channel)
        
        # Try to debit more than balance
        request = wallet_pb2.DebitRequest(
            user_id="user-123",
            amount="1000.00",  # Assuming user has no balance
            currency="USD",
            reference="test"
        )
        
        with pytest.raises(grpc.RpcError) as exc_info:
            stub.Debit(request)
        # Should get INVALID_ARGUMENT or similar
        assert exc_info.value.code() in (
            grpc.StatusCode.INVALID_ARGUMENT,
            grpc.StatusCode.FAILED_PRECONDITION,
        )
    finally:
        client.close()
