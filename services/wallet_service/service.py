"""WalletService business logic."""
import uuid
from decimal import Decimal
from typing import Dict, Tuple

try:
    from generated.proto import wallet_pb2
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from generated.proto import wallet_pb2


class WalletService:
    """In-memory wallet service implementation."""

    def __init__(self):
        # user_id -> currency -> balance
        self._balances: Dict[str, Dict[str, Decimal]] = {}
        self._transactions: Dict[str, Dict] = {}

    def credit(
        self, user_id: str, amount: str, currency: str, reference: str
    ) -> Tuple[str, str]:
        """Credit funds to a wallet."""
        amount_decimal = Decimal(amount)
        if amount_decimal <= 0:
            raise ValueError("Amount must be positive")

        if user_id not in self._balances:
            self._balances[user_id] = {}
        if currency not in self._balances[user_id]:
            self._balances[user_id][currency] = Decimal("0")

        self._balances[user_id][currency] += amount_decimal
        transaction_id = str(uuid.uuid4())
        self._transactions[transaction_id] = {
            "user_id": user_id,
            "amount": amount_decimal,
            "currency": currency,
            "reference": reference,
            "type": "credit",
        }
        return transaction_id, str(self._balances[user_id][currency])

    def debit(
        self, user_id: str, amount: str, currency: str, reference: str
    ) -> Tuple[str, str]:
        """Debit funds from a wallet."""
        amount_decimal = Decimal(amount)
        if amount_decimal <= 0:
            raise ValueError("Amount must be positive")

        balance = self.get_balance(user_id, currency)
        if Decimal(balance) < amount_decimal:
            raise ValueError("Insufficient funds")

        self._balances[user_id][currency] -= amount_decimal
        transaction_id = str(uuid.uuid4())
        self._transactions[transaction_id] = {
            "user_id": user_id,
            "amount": amount_decimal,
            "currency": currency,
            "reference": reference,
            "type": "debit",
        }
        return transaction_id, str(self._balances[user_id][currency])

    def get_balance(self, user_id: str, currency: str) -> str:
        """Get wallet balance."""
        if user_id not in self._balances:
            return "0"
        return str(self._balances[user_id].get(currency, Decimal("0")))
