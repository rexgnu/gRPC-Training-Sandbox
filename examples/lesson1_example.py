#!/usr/bin/env python3
"""Example client for Lesson 1: Hello gRPC."""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from clients.lesson_clients import Lesson1Client


def main():
    """Run Lesson 1 example."""
    client = Lesson1Client(host="localhost", port=50051)
    
    try:
        # Create a user
        print("Creating user...")
        user = client.create_user(email="alice@example.com", name="Alice")
        print(f"Created user: {user.user_id}")
        print(f"Email: {user.email}")
        print(f"Name: {user.name}")
        
        # Get the user
        print("\nRetrieving user...")
        retrieved = client.get_user(user.user_id)
        print(f"Retrieved user: {retrieved.name}")
        print(f"Email: {retrieved.email}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        client.close()


if __name__ == "__main__":
    main()
