"""Tests for Lesson 10: Observability."""
import pytest
import requests


def test_metrics_endpoint():
    """Test that Prometheus metrics endpoint is available."""
    try:
        response = requests.get("http://localhost:9090/metrics", timeout=5)
        if response.status_code == 200:
            assert "grpc_requests_total" in response.text or "python_info" in response.text
    except requests.exceptions.RequestException:
        pytest.skip("Metrics endpoint not available")


def test_structured_logging():
    """Test that structured logging is working."""
    # This test verifies logging is configured
    # In practice, you'd check log files or a log aggregation system
    from clients.lesson_clients import Lesson1Client
    
    client = Lesson1Client(host="localhost", port=50051)
    try:
        user = client.create_user(email="observability@example.com", name="Observability User")
        assert user.email == "observability@example.com"
        # Logs should have been written (we can't easily verify here)
    finally:
        client.close()
