"""Base client utilities."""
import uuid
from typing import Optional

import grpc


class BaseClient:
    """Base class for gRPC clients."""

    def __init__(self, host: str = "localhost", port: int = 50051):
        self.host = host
        self.port = port
        self.channel: Optional[grpc.Channel] = None

    def connect(self):
        """Create a gRPC channel."""
        if self.channel is None:
            self.channel = grpc.insecure_channel(f"{self.host}:{self.port}")
        return self.channel

    def close(self):
        """Close the gRPC channel."""
        if self.channel:
            self.channel.close()
            self.channel = None

    def create_metadata(self, request_id: Optional[str] = None) -> tuple:
        """Create metadata with request ID."""
        if request_id is None:
            request_id = str(uuid.uuid4())
        return (("request-id", request_id),)
