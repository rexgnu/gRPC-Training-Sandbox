"""UserService business logic."""
import time
import uuid
from typing import Dict, Optional

try:
    from generated.proto import user_pb2
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from generated.proto import user_pb2


class UserService:
    """In-memory user service implementation."""

    def __init__(self):
        self._users: Dict[str, user_pb2.User] = {}

    def create_user(self, email: str, name: str) -> user_pb2.User:
        """Create a new user."""
        user_id = str(uuid.uuid4())
        user = user_pb2.User(
            user_id=user_id,
            email=email,
            name=name,
            created_at=int(time.time()),
        )
        self._users[user_id] = user
        return user

    def get_user(self, user_id: str) -> Optional[user_pb2.User]:
        """Get a user by ID."""
        return self._users.get(user_id)
