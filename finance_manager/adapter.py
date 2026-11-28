"""Adapter pattern implementation for external transaction sources."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from finance_manager.transaction import Transaction, TransactionType


@dataclass
class ExternalFreelanceIncome:
    """
    Represents income from an external freelance source.

    This is an external data format that needs to be converted
    to the internal Transaction format using the Adapter pattern.

    Attributes:
        invoice_id: Unique invoice identifier
        client_name: Name of the client
        project_name: Name of the project
        amount: Amount earned
        invoice_date: Date the invoice was issued
        platform: Platform through which work was done (Upwork, Fiverr, etc.)
    """
    invoice_id: str
    client_name: str
    project_name: str
    amount: float
    invoice_date: datetime
    platform: str


@dataclass
class ExternalExpense:
    """
    Represents an expense from an external source (e.g., accounting software).

    Attributes:
        transaction_id: Unique transaction identifier
        vendor_name: Name of the vendor
        amount: Expense amount
        date: Date of the expense
        receipt_url: Optional URL to the receipt
        tax_category: Tax category for the expense
    """
    transaction_id: str
    vendor_name: str
    amount: float
    date: datetime
    receipt_url: Optional[str] = None
    tax_category: Optional[str] = None


class TransactionAdapter:
    """
    Adapter pattern implementation for converting external transactions to internal format.

    Adapts external data sources (freelance platforms, accounting software, etc.)
    into the internal Transaction format used by the finance manager.

    This demonstrates the Adapter pattern by bridging incompatible interfaces.
    """

    @staticmethod
    def adapt_freelance_income(external_income: ExternalFreelanceIncome) -> Transaction:
        """
        Convert external freelance income to internal Transaction.

        Args:
            external_income: External freelance income data

        Returns:
            Transaction object compatible with internal system

        Raises:
            ValueError: If conversion fails or data is invalid
        """
        if not isinstance(external_income, ExternalFreelanceIncome):
            raise ValueError("Must provide ExternalFreelanceIncome object")

        if external_income.amount <= 0:
            raise ValueError(f"Amount must be positive, got {external_income.amount}")

        # Create description from external data
        description = (
            f"Freelance project '{external_income.project_name}' "
            f"from {external_income.client_name} "
            f"(Invoice: {external_income.invoice_id}) "
            f"via {external_income.platform}"
        )

        return Transaction(
            amount=external_income.amount,
            transaction_type=TransactionType.INCOME,
            description=description,
            timestamp=external_income.invoice_date,
            category=f"Freelance - {external_income.platform}"
        )

    @staticmethod
    def adapt_external_expense(external_expense: ExternalExpense) -> Transaction:
        """
        Convert external expense to internal Transaction.

        Args:
            external_expense: External expense data

        Returns:
            Transaction object compatible with internal system

        Raises:
            ValueError: If conversion fails or data is invalid
        """
        if not isinstance(external_expense, ExternalExpense):
            raise ValueError("Must provide ExternalExpense object")

        if external_expense.amount <= 0:
            raise ValueError(f"Amount must be positive, got {external_expense.amount}")

        # Create description from external data
        description = f"Expense at {external_expense.vendor_name}"
        if external_expense.receipt_url:
            description += f" (Receipt: {external_expense.receipt_url})"

        return Transaction(
            amount=external_expense.amount,
            transaction_type=TransactionType.EXPENSE,
            description=description,
            timestamp=external_expense.date,
            category=external_expense.tax_category or "Uncategorized"
        )

    @staticmethod
    def adapt_multiple_freelance_incomes(
        incomes: list[ExternalFreelanceIncome]
    ) -> list[Transaction]:
        """
        Convert multiple external freelance incomes to Transactions.

        Args:
            incomes: List of external freelance income objects

        Returns:
            List of Transaction objects
        """
        return [TransactionAdapter.adapt_freelance_income(income) for income in incomes]

    @staticmethod
    def adapt_multiple_expenses(
        expenses: list[ExternalExpense]
    ) -> list[Transaction]:
        """
        Convert multiple external expenses to Transactions.

        Args:
            expenses: List of external expense objects

        Returns:
            List of Transaction objects
        """
        return [TransactionAdapter.adapt_external_expense(expense) for expense in expenses]


class APITransactionAdapter:
    """
    Adapter for converting API responses to Transactions.

    Demonstrates Adapter pattern for converting JSON/dict data from APIs
    to internal Transaction format.
    """

    @staticmethod
    def from_dict(data: dict) -> Transaction:
        """
        Convert dictionary/JSON data to Transaction.

        Args:
            data: Dictionary containing transaction data with keys:
                - amount: float
                - type: "income" or "expense"
                - description: str
                - timestamp: str (ISO format) or datetime
                - category: str (optional)

        Returns:
            Transaction object

        Raises:
            ValueError: If required fields are missing or invalid
        """
        required_fields = ["amount", "type", "description", "timestamp"]
        missing = [f for f in required_fields if f not in data]
        if missing:
            raise ValueError(f"Missing required fields: {missing}")

        try:
            # Parse transaction type
            tx_type_str = data["type"].lower()
            if tx_type_str == "income":
                tx_type = TransactionType.INCOME
            elif tx_type_str == "expense":
                tx_type = TransactionType.EXPENSE
            else:
                raise ValueError(f"Invalid transaction type: {tx_type_str}")

            # Parse timestamp
            timestamp = data["timestamp"]
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp)

            return Transaction(
                amount=float(data["amount"]),
                transaction_type=tx_type,
                description=str(data["description"]),
                timestamp=timestamp,
                category=data.get("category")
            )
        except (KeyError, ValueError, TypeError) as e:
            raise ValueError(f"Error converting API data to Transaction: {e}")
