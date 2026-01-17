"""Tests for Lesson 2: Protos & API Design."""
import pytest

from clients.lesson_clients import Lesson1Client
from generated.proto import user_pb2


def test_backward_compatibility():
    """Test that adding a new field doesn't break old clients."""
    client = Lesson1Client(host="localhost", port=50051)
    try:
        # Old client (doesn't know about phone field)
        user = client.create_user(email="compat@example.com", name="Compat User")
        assert user.email == "compat@example.com"
        # Phone field should exist (defaults to empty string)
        assert hasattr(user, "phone")
        assert user.phone == ""  # Default value
    finally:
        client.close()


def test_new_field_usage():
    """Test that new fields can be used by new clients."""
    # This test verifies the proto has been updated with new fields
    # In a real scenario, you'd regenerate code and use the new field
    user = user_pb2.User()
    assert hasattr(user, "phone")
    user.phone = "+1234567890"
    assert user.phone == "+1234567890"
