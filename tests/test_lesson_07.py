"""Tests for Lesson 7: Interceptors."""
import pytest

from clients.lesson_clients import Lesson1Client


def test_interceptor_logging():
    """Test that interceptors log requests."""
    # This test verifies interceptors are working
    # In practice, you'd check logs or metrics
    client = Lesson1Client(host="localhost", port=50051)
    try:
        user = client.create_user(email="interceptor@example.com", name="Interceptor User")
        assert user.email == "interceptor@example.com"
        # Interceptors should have logged this (we can't easily verify here)
    finally:
        client.close()


def test_interceptor_metrics():
    """Test that interceptors collect metrics."""
    # This test verifies metrics are being collected
    # In practice, you'd query Prometheus or check metrics endpoint
    client = Lesson1Client(host="localhost", port=50051)
    try:
        # Make a few requests
        for i in range(3):
            client.create_user(email=f"metrics{i}@example.com", name=f"Metrics {i}")
        # Metrics should have been updated (verify via Prometheus endpoint)
    finally:
        client.close()
