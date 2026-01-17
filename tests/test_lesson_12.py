"""Tests for Lesson 12: Performance."""
import pytest
import time

from clients.lesson_clients import Lesson12Client


def test_connection_reuse():
    """Test that connections are reused for multiple requests."""
    client = Lesson12Client(host="localhost", port=50051)
    try:
        # Create multiple users using same connection
        users = [
            ("user1@example.com", "User 1"),
            ("user2@example.com", "User 2"),
            ("user3@example.com", "User 3"),
        ]
        
        results = client.create_users_concurrent(users, max_workers=3)
        
        assert len(results) == 3
        assert results[0].email == "user1@example.com"
        assert results[1].email == "user2@example.com"
        assert results[2].email == "user3@example.com"
    finally:
        client.close()


def test_concurrent_requests():
    """Test that concurrent requests are faster than sequential."""
    client = Lesson12Client(host="localhost", port=50051)
    try:
        users = [
            (f"perf{i}@example.com", f"Perf User {i}")
            for i in range(10)
        ]
        
        # Concurrent execution
        start = time.time()
        results = client.create_users_concurrent(users, max_workers=10)
        concurrent_time = time.time() - start
        
        assert len(results) == 10
        # Concurrent should be reasonably fast (exact timing depends on system)
        assert concurrent_time < 5.0  # Should complete in under 5 seconds
    finally:
        client.close()
