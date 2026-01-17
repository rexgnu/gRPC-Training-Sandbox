"""UserService gRPC server."""
import grpc
from concurrent import futures

try:
    from generated.proto import user_pb2, user_pb2_grpc
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from generated.proto import user_pb2, user_pb2_grpc

from services.user_service.service import UserService


class UserServiceServicer(user_pb2_grpc.UserServiceServicer):
    """Implementation of UserService."""

    def __init__(self):
        self.service = UserService()

    def CreateUser(self, request, context):
        """Create a new user."""
        user = self.service.create_user(request.email, request.name)
        return user_pb2.CreateUserResponse(user=user)

    def GetUser(self, request, context):
        """Get a user by ID."""
        user = self.service.get_user(request.user_id)
        if not user:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"User {request.user_id} not found")
            return user_pb2.GetUserResponse()
        return user_pb2.GetUserResponse(user=user)


def serve(port: int = 50051):
    """Start the UserService server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_pb2_grpc.add_UserServiceServicer_to_server(
        UserServiceServicer(), server
    )
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"UserService listening on port {port}")
    return server


if __name__ == "__main__":
    server = serve()
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        server.stop(0)
