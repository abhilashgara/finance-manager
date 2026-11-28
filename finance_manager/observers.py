"""Observer implementations - Observer pattern for balance notifications."""

from typing import Optional, List, Callable
from finance_manager.balance import BalanceObserver
from finance_manager.transaction import Transaction


class LowBalanceAlertObserver(BalanceObserver):
    """
    Observer that triggers an alert when balance falls below a threshold.

    Implements the Observer pattern to monitor balance and alert users
    when funds are running low.

    Attributes:
        threshold: Minimum balance before alert
        alert_callbacks: List of functions to call when alert is triggered
    """

    def __init__(self, threshold: float = 100.0):
        """
        Initialize the low balance alert observer.

        Args:
            threshold: Balance threshold below which to trigger alert

        Raises:
            ValueError: If threshold is negative
        """
        if threshold < 0:
            raise ValueError(f"Threshold cannot be negative, got {threshold}")
        self.threshold = threshold
        self.alert_callbacks: List[Callable] = []
        self._last_alert_balance: Optional[float] = None

    def register_alert_callback(self, callback: Callable) -> None:
        """
        Register a function to call when alert is triggered.

        Args:
            callback: Function to call with (balance, threshold) parameters
        """
        if callable(callback):
            self.alert_callbacks.append(callback)

    def update(self, balance: float, transaction: Optional[Transaction] = None) -> None:
        """
        Check balance and trigger alert if below threshold.

        Args:
            balance: Current balance
            transaction: The transaction that caused the change
        """
        # Trigger alert only if balance drops below threshold and wasn't already alerted
        if balance < self.threshold and (
            self._last_alert_balance is None or balance < self._last_alert_balance
        ):
            self._trigger_alert(balance)
            self._last_alert_balance = balance
        elif balance >= self.threshold:
            # Reset alert state when balance recovers
            self._last_alert_balance = None

    def _trigger_alert(self, balance: float) -> None:
        """
        Trigger the low balance alert.

        Args:
            balance: Current balance
        """
        alert_message = (
            f"⚠️  LOW BALANCE ALERT ⚠️\n"
            f"Current balance (${balance:.2f}) has fallen below "
            f"the threshold of ${self.threshold:.2f}!"
        )
        print(alert_message)

        # Execute registered callbacks
        for callback in self.alert_callbacks:
            try:
                callback(balance, self.threshold)
            except Exception as e:
                print(f"Error executing alert callback: {e}")


class PrintBalanceObserver(BalanceObserver):
    """
    Observer that prints balance information whenever it changes.

    Implements the Observer pattern to display current balance details
    after each transaction.

    Attributes:
        verbose: If True, prints detailed transaction information
    """

    def __init__(self, verbose: bool = False):
        """
        Initialize the print balance observer.

        Args:
            verbose: If True, show detailed information
        """
        self.verbose = verbose

    def update(self, balance: float, transaction: Optional[Transaction] = None) -> None:
        """
        Print balance information.

        Args:
            balance: Current balance
            transaction: The transaction that caused the change
        """
        if self.verbose:
            print("\n" + "=" * 50)
            if transaction:
                print(f"📝 Transaction Applied: {transaction}")
            print(f"💰 Current Balance: ${balance:.2f}")
            print("=" * 50 + "\n")
        else:
            if transaction:
                print(f"Transaction: {transaction}")
            print(f"Balance: ${balance:.2f}")


class CategoryTrackerObserver(BalanceObserver):
    """
    Observer that tracks spending by category.

    Extends the Observer pattern to analyze transaction patterns
    and provide spending insights.

    Attributes:
        categories: Dictionary tracking spending by category
    """

    def __init__(self):
        """Initialize the category tracker observer."""
        self.categories: dict = {}

    def update(self, balance: float, transaction: Optional[Transaction] = None) -> None:
        """
        Track transaction by category.

        Args:
            balance: Current balance (unused but required by interface)
            transaction: The transaction to track
        """
        if transaction and transaction.category:
            if transaction.category not in self.categories:
                self.categories[transaction.category] = {
                    "income": 0.0,
                    "expense": 0.0,
                    "count": 0
                }

            category_data = self.categories[transaction.category]
            if transaction.transaction_type.value == "income":
                category_data["income"] += transaction.amount
            else:
                category_data["expense"] += transaction.amount
            category_data["count"] += 1

    def get_category_summary(self) -> str:
        """Get summary of spending by category."""
        if not self.categories:
            return "No categorized transactions yet."

        summary = "\n📊 Spending by Category:\n"
        for category, data in self.categories.items():
            net = data["income"] - data["expense"]
            summary += (
                f"  {category}:\n"
                f"    Income: ${data['income']:.2f} | "
                f"Expenses: ${data['expense']:.2f} | "
                f"Net: ${net:.2f} ({data['count']} transactions)\n"
            )
        return summary
