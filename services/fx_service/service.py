"""FxService business logic."""
import time
import uuid
from decimal import Decimal

# Simple mock FX rates (in production, this would fetch from an API)
FX_RATES = {
    ("USD", "EUR"): 0.85,
    ("EUR", "USD"): 1.18,
    ("USD", "GBP"): 0.79,
    ("GBP", "USD"): 1.27,
    ("USD", "JPY"): 150.0,
    ("JPY", "USD"): 0.0067,
}


class FxService:
    """In-memory FX service implementation."""

    def get_quote(
        self, from_currency: str, to_currency: str, amount: str
    ) -> dict:
        """Get an FX quote."""
        if from_currency == to_currency:
            rate = 1.0
        else:
            rate = FX_RATES.get(
                (from_currency, to_currency),
                FX_RATES.get((to_currency, from_currency), 1.0) ** -1,
            )

        from_amount = Decimal(amount)
        to_amount = from_amount * Decimal(str(rate))

        return {
            "from_currency": from_currency,
            "to_currency": to_currency,
            "from_amount": str(from_amount),
            "to_amount": str(to_amount),
            "rate": float(rate),
            "expires_at": int(time.time()) + 300,  # 5 minutes
            "quote_id": str(uuid.uuid4()),
        }
