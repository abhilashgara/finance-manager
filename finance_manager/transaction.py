"""Transaction module - defines transaction types and structure."""

from enum import Enum
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


class TransactionType(Enum):
    """Enumeration of transaction types."""
    INCOME = "income"
    EXPENSE = "expense"


@dataclass
class Transaction:
    """
    Represents a financial transaction.

    Attributes:
        amount: The transaction amount (must be positive)
        transaction_type: Type of transaction (INCOME or EXPENSE)
        description: Description of the transaction
        timestamp: When the transaction occurred
        category: Optional category for the transaction
    """
    amount: float
    transaction_type: TransactionType
    description: str
    timestamp: datetime
    category: Optional[str] = None

    def __post_init__(self):
        """Validate transaction after initialization."""
        if self.amount <= 0:
            raise ValueError(f"Transaction amount must be positive, got {self.amount}")
        if not isinstance(self.transaction_type, TransactionType):
            raise ValueError(f"Invalid transaction type: {self.transaction_type}")
        if not self.description or not isinstance(self.description, str):
            raise ValueError("Description must be a non-empty string")

    def __str__(self) -> str:
        """Return string representation of transaction."""
        return (
            f"{self.transaction_type.value.upper()}: ${self.amount:.2f} - "
            f"{self.description} ({self.timestamp.strftime('%Y-%m-%d %H:%M:%S')})"
        )

    def get_signed_amount(self) -> float:
        """
        Return the amount with the appropriate sign.

        Returns:
            Positive for INCOME, negative for EXPENSE
        """
        if self.transaction_type == TransactionType.INCOME:
            return self.amount
        else:
            return -self.amount
