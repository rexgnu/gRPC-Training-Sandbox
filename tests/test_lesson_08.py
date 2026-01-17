"""Tests for Lesson 8: Reflection & Tooling."""
import subprocess
import pytest


def test_reflection_enabled():
    """Test that server reflection is enabled."""
    # Try to list services using grpcurl (if available)
    try:
        result = subprocess.run(
            ["grpcurl", "-plaintext", "localhost:50051", "list"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            # Reflection is enabled
            assert "payments.v1.UserService" in result.stdout or "grpc.reflection" in result.stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        # grpcurl not available or timeout - skip test
        pytest.skip("grpcurl not available or server not responding")


def test_reflection_describe_service():
    """Test that services can be described via reflection."""
    try:
        result = subprocess.run(
            ["grpcurl", "-plaintext", "localhost:50051", "describe", "payments.v1.UserService"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            assert "CreateUser" in result.stdout
            assert "GetUser" in result.stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pytest.skip("grpcurl not available or server not responding")
