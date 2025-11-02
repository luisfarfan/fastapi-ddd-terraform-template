"""Money Value Object - Inmutable."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Money:
    """Represents money with amount and currency.

    Value Object: Immutable, compared by value.
    """

    amount: Decimal
    currency: str = "PEN"

    def __post_init__(self):
        """Validate invariants."""
        if not isinstance(self.amount, Decimal):
            object.__setattr__(self, "amount", Decimal(str(self.amount)))

        if self.currency not in ["PEN", "USD", "EUR", "CLP", "ARS", "BRL"]:
            raise ValueError(f"Invalid currency: {self.currency}")

    def is_positive(self) -> bool:
        """Check if amount is positive."""
        return self.amount > 0

    def is_negative(self) -> bool:
        """Check if amount is negative."""
        return self.amount < 0

    def abs(self) -> "Money":
        """Get absolute value."""
        return Money(abs(self.amount), self.currency)

    def negate(self) -> "Money":
        """Negate the amount (expense vs income)."""
        return Money(-self.amount, self.currency)

    def add(self, other: "Money") -> "Money":
        """Add two money objects (must have same currency)."""
        if self.currency != other.currency:
            raise ValueError(
                f"Cannot add different currencies: {self.currency} and {other.currency}"
            )
        return Money(self.amount + other.amount, self.currency)

    def __str__(self) -> str:
        """String representation."""
        return f"{self.currency} {self.amount}"

    def __repr__(self) -> str:
        """Debug representation."""
        return f"Money(amount={self.amount}, currency='{self.currency}')"
