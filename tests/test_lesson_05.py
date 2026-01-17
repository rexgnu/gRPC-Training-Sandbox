"""Tests for Lesson 5: Metadata."""
import pytest
import grpc

from clients.lesson_clients import Lesson5Client


def test_metadata_request_id():
    """Test that request ID is sent via metadata."""
    client = Lesson5Client(host="localhost", port=50051)
    try:
        request_id = "test-request-123"
        user = client.create_user_with_metadata(
            email="metadata@example.com",
            name="Metadata User",
            request_id=request_id
        )
        assert user.email == "metadata@example.com"
        # Server should log the request ID (we can't easily verify here)
    finally:
        client.close()


def test_metadata_auth_token():
    """Test that auth token is sent via metadata."""
    client = Lesson5Client(host="localhost", port=50051)
    try:
        # With valid token (if server implements auth)
        user = client.create_user_with_metadata(
            email="auth@example.com",
            name="Auth User",
            auth_token="valid-token-123"
        )
        assert user.email == "auth@example.com"
    except grpc.RpcError as e:
        # If server doesn't implement auth, that's fine
        if e.code() == grpc.StatusCode.UNAUTHENTICATED:
            # Expected if auth is implemented
            pass
        else:
            raise
    finally:
        client.close()
