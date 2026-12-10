from decimal import Decimal, InvalidOperation


class Money:
    def __init__(self, amount: Decimal | int | str, currency: str = "EUR"):
        try:
            value = amount if isinstance(amount, Decimal) else Decimal(str(amount))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError("Invalid monetary amount") from exc
        if not currency or len(currency.strip()) != 3:
            raise ValueError("Currency must be a 3-letter code")
        self.amount = value
        self.currency = currency.upper()

    def __eq__(self, other: object) -> bool:
        return (
            isinstance(other, Money)
            and self.amount == other.amount
            and self.currency == other.currency
        )

    def __repr__(self) -> str:
        return f"Money({self.amount!r}, {self.currency!r})"
