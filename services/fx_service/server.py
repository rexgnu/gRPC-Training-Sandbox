"""FxService gRPC server."""
import grpc
from concurrent import futures

try:
    from generated.proto import fx_pb2, fx_pb2_grpc
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from generated.proto import fx_pb2, fx_pb2_grpc

from services.fx_service.service import FxService


class FxServiceServicer(fx_pb2_grpc.FxServiceServicer):
    """Implementation of FxService."""

    def __init__(self):
        self.service = FxService()

    def GetQuote(self, request, context):
        """Get an FX quote."""
        quote = self.service.get_quote(
            request.from_currency, request.to_currency, request.amount
        )
        return fx_pb2.GetQuoteResponse(
            from_currency=quote["from_currency"],
            to_currency=quote["to_currency"],
            from_amount=quote["from_amount"],
            to_amount=quote["to_amount"],
            rate=quote["rate"],
            expires_at=quote["expires_at"],
            quote_id=quote["quote_id"],
        )


def serve(port: int = 50053):
    """Start the FxService server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    fx_pb2_grpc.add_FxServiceServicer_to_server(
        FxServiceServicer(), server
    )
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"FxService listening on port {port}")
    return server


if __name__ == "__main__":
    server = serve()
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        server.stop(0)
