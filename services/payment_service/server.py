"""PaymentService gRPC server."""
import grpc
import time
from concurrent import futures

try:
    from generated.proto import payment_pb2, payment_pb2_grpc
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from generated.proto import payment_pb2, payment_pb2_grpc

from services.payment_service.service import PaymentService


class PaymentServiceServicer(payment_pb2_grpc.PaymentServiceServicer):
    """Implementation of PaymentService."""

    def __init__(self, failure_rate: float = 0.0):
        self.service = PaymentService()
        self.failure_rate = failure_rate
        self._request_count = 0

    def InitiatePayment(self, request, context):
        """Initiate a new payment."""
        # Simulate random failures for Lesson 9
        self._request_count += 1
        if self.failure_rate > 0 and (self._request_count % 10) < (
            self.failure_rate * 10
        ):
            context.set_code(grpc.StatusCode.UNAVAILABLE)
            context.set_details("Simulated server error")
            return payment_pb2.InitiatePaymentResponse()

        payment = self.service.initiate_payment(
            request.from_user_id,
            request.to_user_id,
            request.amount,
            request.currency,
            request.idempotency_key if request.idempotency_key else None,
            request.description,
        )

        return payment_pb2.InitiatePaymentResponse(
            payment_id=payment.payment_id,
            status=payment.status,
            created_at=payment.created_at,
        )

    def GetPaymentStatus(self, request, context):
        """Get payment status."""
        payment = self.service.get_payment(request.payment_id)
        if not payment:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"Payment {request.payment_id} not found")
            return payment_pb2.GetPaymentStatusResponse()

        return payment_pb2.GetPaymentStatusResponse(payment=payment)

    def StreamPaymentStatus(self, request, context):
        """Stream payment status updates (server streaming)."""
        payment = self.service.get_payment(request.payment_id)
        if not payment:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"Payment {request.payment_id} not found")
            return

        # Stream status updates
        last_status = None
        while True:
            payment = self.service.get_payment(request.payment_id)
            if not payment:
                break

            if payment.status != last_status:
                yield payment_pb2.PaymentStatusUpdate(
                    payment_id=payment.payment_id,
                    status=payment.status,
                    message=f"Payment status changed to {payment_pb2.PaymentStatus.Name(payment.status)}",
                    timestamp=int(time.time()),
                )
                last_status = payment.status

                # Stop streaming when payment is completed or failed
                if payment.status in (
                    payment_pb2.PAYMENT_STATUS_COMPLETED,
                    payment_pb2.PAYMENT_STATUS_FAILED,
                    payment_pb2.PAYMENT_STATUS_CANCELLED,
                ):
                    break

            time.sleep(0.5)

            # Check if client disconnected
            if context.is_active():
                continue
            else:
                break


def serve(port: int = 50054, failure_rate: float = 0.0):
    """Start the PaymentService server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    payment_pb2_grpc.add_PaymentServiceServicer_to_server(
        PaymentServiceServicer(failure_rate=failure_rate), server
    )
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"PaymentService listening on port {port}")
    return server


if __name__ == "__main__":
    server = serve()
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        server.stop(0)
