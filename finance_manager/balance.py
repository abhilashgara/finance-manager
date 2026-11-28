"""Balance module - Singleton pattern for managing account balance."""

from typing import List, Optional
from finance_manager.transaction import Transaction, TransactionType


class BalanceObserver:
    """
    Abstract base class for balance observers.

    Implements the Observer pattern to handle balance change notifications.
    """

    def update(self, balance: float, transaction: Optional[Transaction] = None) -> None:
        """
        Called when balance changes.

        Args:
            balance: Current balance after transaction
            transaction: The transaction that caused the change (if any)
        """
        raise NotImplementedError("Subclasses must implement update()")


class Balance:
    """
    Singleton class managing the account balance.

    Uses Singleton pattern to ensure only one balance instance exists.
    Implements Observer pattern to notify subscribers of balance changes.

    Attributes:
        _instance: Class variable holding the singleton instance
        _initial_balance: Starting balance
        _current_balance: Current account balance
        _observers: List of observers to notify on changes
        _transaction_history: List of all transactions
    """

    _instance: Optional['Balance'] = None
    _initialized: bool = False

    def __new__(cls, initial_balance: float = 0.0):
        """
        Create or return the singleton instance.

        Args:
            initial_balance: Starting balance (only used on first instantiation)

        Returns:
            The singleton Balance instance
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, initial_balance: float = 0.0):
        """
        Initialize the balance (only on first instantiation due to Singleton pattern).

        Args:
            initial_balance: Starting balance amount

        Raises:
            ValueError: If initial_balance is negative
        """
        # Prevent re-initialization due to Singleton pattern
        if Balance._initialized:
            return

        if initial_balance < 0:
            raise ValueError(f"Initial balance cannot be negative, got {initial_balance}")

        self._initial_balance = initial_balance
        self._current_balance = initial_balance
        self._observers: List[BalanceObserver] = []
        self._transaction_history: List[Transaction] = []
        Balance._initialized = True

    @classmethod
    def reset_singleton(cls) -> None:
        """
        Reset the singleton instance (useful for testing).
        WARNING: Only use in test environments.
        """
        cls._instance = None
        cls._initialized = False

    def register_observer(self, observer: BalanceObserver) -> None:
        """
        Register an observer to be notified of balance changes.

        Args:
            observer: An observer implementing BalanceObserver interface
        """
        if observer not in self._observers:
            self._observers.append(observer)

    def unregister_observer(self, observer: BalanceObserver) -> None:
        """
        Unregister an observer.

        Args:
            observer: The observer to remove
        """
        if observer in self._observers:
            self._observers.remove(observer)

    def _notify_observers(self, transaction: Optional[Transaction] = None) -> None:
        """
        Notify all observers of a balance change.

        Args:
            transaction: The transaction that caused the change
        """
        for observer in self._observers:
            observer.update(self._current_balance, transaction)

    def add_transaction(self, transaction: Transaction) -> None:
        """
        Add a transaction and update balance.

        Args:
            transaction: The transaction to add

        Raises:
            ValueError: If transaction is invalid
        """
        if not isinstance(transaction, Transaction):
            raise ValueError("Must provide a valid Transaction object")

        # Update balance based on transaction type
        self._current_balance += transaction.get_signed_amount()

        # Record transaction
        self._transaction_history.append(transaction)

        # Notify observers
        self._notify_observers(transaction)

    def get_balance(self) -> float:
        """Get current balance."""
        return self._current_balance

    def get_transaction_history(self) -> List[Transaction]:
        """Get list of all transactions."""
        return self._transaction_history.copy()

    def get_total_income(self) -> float:
        """Calculate total income from all transactions."""
        return sum(
            t.amount for t in self._transaction_history
            if t.transaction_type == TransactionType.INCOME
        )

    def get_total_expenses(self) -> float:
        """Calculate total expenses from all transactions."""
        return sum(
            t.amount for t in self._transaction_history
            if t.transaction_type == TransactionType.EXPENSE
        )

    def reset_for_testing(self, initial_balance: float = 0.0) -> None:
        """
        Reset balance state for testing purposes.

        Args:
            initial_balance: New starting balance
        """
        self._current_balance = initial_balance
        self._transaction_history.clear()
        self._notify_observers()

    def __str__(self) -> str:
        """Return string representation of balance."""
        return (
            f"Balance: ${self._current_balance:.2f} | "
            f"Income: ${self.get_total_income():.2f} | "
            f"Expenses: ${self.get_total_expenses():.2f}"
        )
