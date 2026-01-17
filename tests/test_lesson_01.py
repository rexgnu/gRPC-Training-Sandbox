"""Tests for Lesson 1: Hello gRPC."""
import pytest
import grpc

from clients.lesson_clients import Lesson1Client
from generated.proto import user_pb2


def test_create_user():
    """Test creating a user via gRPC."""
    client = Lesson1Client(host="localhost", port=50051)
    try:
        user = client.create_user(email="test@example.com", name="Test User")
        assert user.email == "test@example.com"
        assert user.name == "Test User"
        assert user.user_id
    finally:
        client.close()


def test_get_user():
    """Test retrieving a user via gRPC."""
    client = Lesson1Client(host="localhost", port=50051)
    try:
        # Create user first
        created = client.create_user(email="get@example.com", name="Get User")
        user_id = created.user_id
        
        # Get user
        retrieved = client.get_user(user_id)
        assert retrieved.user_id == user_id
        assert retrieved.email == "get@example.com"
        assert retrieved.name == "Get User"
    finally:
        client.close()


def test_get_nonexistent_user():
    """Test getting a user that doesn't exist."""
    client = Lesson1Client(host="localhost", port=50051)
    try:
        with pytest.raises(grpc.RpcError) as exc_info:
            client.get_user("nonexistent-id")
        assert exc_info.value.code() == grpc.StatusCode.NOT_FOUND
    finally:
        client.close()
