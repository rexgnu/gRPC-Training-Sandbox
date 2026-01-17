"""WalletService gRPC server."""
import grpc
from concurrent import futures

try:
    from generated.proto import wallet_pb2, wallet_pb2_grpc
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from generated.proto import wallet_pb2, wallet_pb2_grpc

from services.wallet_service.service import WalletService


class WalletServiceServicer(wallet_pb2_grpc.WalletServiceServicer):
    """Implementation of WalletService."""

    def __init__(self):
        self.service = WalletService()

    def Credit(self, request, context):
        """Credit funds to a wallet."""
        try:
            transaction_id, new_balance = self.service.credit(
                request.user_id,
                request.amount,
                request.currency,
                request.reference,
            )
            return wallet_pb2.CreditResponse(
                transaction_id=transaction_id,
                new_balance=new_balance,
                currency=request.currency,
            )
        except ValueError as e:
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details(str(e))
            return wallet_pb2.CreditResponse()

    def Debit(self, request, context):
        """Debit funds from a wallet."""
        try:
            transaction_id, new_balance = self.service.debit(
                request.user_id,
                request.amount,
                request.currency,
                request.reference,
            )
            return wallet_pb2.DebitResponse(
                transaction_id=transaction_id,
                new_balance=new_balance,
                currency=request.currency,
            )
        except ValueError as e:
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details(str(e))
            return wallet_pb2.DebitResponse()

    def GetBalance(self, request, context):
        """Get wallet balance."""
        balance = self.service.get_balance(request.user_id, request.currency)
        return wallet_pb2.GetBalanceResponse(
            balance=balance, currency=request.currency
        )

    def BatchCredit(self, request_iterator, context):
        """Process multiple credit requests via client streaming."""
        processed_count = 0
        total_amount = 0
        currency = None
        transaction_ids = []

        for request in request_iterator:
            try:
                transaction_id, _ = self.service.credit(
                    request.user_id,
                    request.amount,
                    request.currency,
                    request.reference,
                )
                processed_count += 1
                total_amount += float(request.amount)
                currency = request.currency
                transaction_ids.append(transaction_id)
            except ValueError:
                # Skip invalid requests
                pass

        return wallet_pb2.BatchCreditResponse(
            processed_count=processed_count,
            total_amount=str(total_amount),
            currency=currency or "USD",
            transaction_ids=transaction_ids,
        )


def serve(port: int = 50052):
    """Start the WalletService server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    wallet_pb2_grpc.add_WalletServiceServicer_to_server(
        WalletServiceServicer(), server
    )
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"WalletService listening on port {port}")
    return server


if __name__ == "__main__":
    server = serve()
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        server.stop(0)
