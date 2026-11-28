"""Comprehensive unit tests for Personal Finance Manager."""

import pytest
from datetime import datetime
from finance_manager.transaction import Transaction, TransactionType
from finance_manager.balance import Balance, BalanceObserver
from finance_manager.observers import (
    LowBalanceAlertObserver,
    PrintBalanceObserver,
    CategoryTrackerObserver,
)
from finance_manager.adapter import (
    TransactionAdapter,
    ExternalFreelanceIncome,
    ExternalExpense,
    APITransactionAdapter,
)
from finance_manager.budgeting_strategy import (
    FiftyThirtyTwentyStrategy,
    ZeroBasedBudgetingStrategy,
    FreelancerBudgetingStrategy,
    BudgetPlanner,
)


# ==================================================================
# TRANSACTION TESTS
# ==================================================================

class TestTransaction:
    """Test cases for Transaction class."""

    def test_transaction_creation_income(self):
        """Test creating an income transaction."""
        tx = Transaction(
            amount=1000.0,
            transaction_type=TransactionType.INCOME,
            description="Freelance work",
            timestamp=datetime.now(),
            category="Freelance"
        )
        assert tx.amount == 1000.0
        assert tx.transaction_type == TransactionType.INCOME
        assert tx.description == "Freelance work"
        assert tx.category == "Freelance"

    def test_transaction_creation_expense(self):
        """Test creating an expense transaction."""
        tx = Transaction(
            amount=50.0,
            transaction_type=TransactionType.EXPENSE,
            description="Groceries",
            timestamp=datetime.now()
        )
        assert tx.amount == 50.0
        assert tx.transaction_type == TransactionType.EXPENSE

    def test_transaction_invalid_amount(self):
        """Test that transaction rejects negative/zero amounts."""
        with pytest.raises(ValueError):
            Transaction(
                amount=-100.0,
                transaction_type=TransactionType.INCOME,
                description="Invalid",
                timestamp=datetime.now()
            )

        with pytest.raises(ValueError):
            Transaction(
                amount=0.0,
                transaction_type=TransactionType.INCOME,
                description="Invalid",
                timestamp=datetime.now()
            )

    def test_transaction_get_signed_amount(self):
        """Test that get_signed_amount returns correct sign."""
        income_tx = Transaction(
            amount=1000.0,
            transaction_type=TransactionType.INCOME,
            description="Income",
            timestamp=datetime.now()
        )
        assert income_tx.get_signed_amount() == 1000.0

        expense_tx = Transaction(
            amount=100.0,
            transaction_type=TransactionType.EXPENSE,
            description="Expense",
            timestamp=datetime.now()
        )
        assert expense_tx.get_signed_amount() == -100.0


# ==================================================================
# BALANCE TESTS (SINGLETON PATTERN)
# ==================================================================

class TestBalance:
    """Test cases for Balance (Singleton) class."""

    @pytest.fixture(autouse=True)
    def cleanup(self):
        """Reset singleton before each test."""
        Balance.reset_singleton()
        yield
        Balance.reset_singleton()

    def test_singleton_pattern(self):
        """Test that Balance follows Singleton pattern."""
        balance1 = Balance(initial_balance=1000.0)
        balance2 = Balance(initial_balance=5000.0)

        # Should be same instance
        assert balance1 is balance2
        # Initial balance should be from first instantiation
        assert balance1.get_balance() == 1000.0

    def test_initial_balance(self):
        """Test balance initialization."""
        balance = Balance(initial_balance=2000.0)
        assert balance.get_balance() == 2000.0

    def test_negative_initial_balance_raises_error(self):
        """Test that negative initial balance raises error."""
        with pytest.raises(ValueError):
            Balance(initial_balance=-100.0)

    def test_add_income_transaction(self):
        """Test adding an income transaction."""
        balance = Balance(initial_balance=1000.0)

        tx = Transaction(
            amount=500.0,
            transaction_type=TransactionType.INCOME,
            description="Bonus",
            timestamp=datetime.now()
        )

        balance.add_transaction(tx)
        assert balance.get_balance() == 1500.0

    def test_add_expense_transaction(self):
        """Test adding an expense transaction."""
        balance = Balance(initial_balance=1000.0)

        tx = Transaction(
            amount=200.0,
            transaction_type=TransactionType.EXPENSE,
            description="Groceries",
            timestamp=datetime.now()
        )

        balance.add_transaction(tx)
        assert balance.get_balance() == 800.0

    def test_multiple_transactions(self):
        """Test adding multiple transactions."""
        balance = Balance(initial_balance=1000.0)

        tx1 = Transaction(
            amount=500.0,
            transaction_type=TransactionType.INCOME,
            description="Income",
            timestamp=datetime.now()
        )
        tx2 = Transaction(
            amount=200.0,
            transaction_type=TransactionType.EXPENSE,
            description="Expense",
            timestamp=datetime.now()
        )

        balance.add_transaction(tx1)
        balance.add_transaction(tx2)
        assert balance.get_balance() == 1300.0

    def test_transaction_history(self):
        """Test that transaction history is maintained."""
        balance = Balance(initial_balance=1000.0)

        tx = Transaction(
            amount=100.0,
            transaction_type=TransactionType.EXPENSE,
            description="Test",
            timestamp=datetime.now()
        )

        balance.add_transaction(tx)
        history = balance.get_transaction_history()
        assert len(history) == 1
        assert history[0].description == "Test"

    def test_total_income_calculation(self):
        """Test calculation of total income."""
        balance = Balance(initial_balance=1000.0)

        balance.add_transaction(Transaction(
            amount=500.0,
            transaction_type=TransactionType.INCOME,
            description="Income 1",
            timestamp=datetime.now()
        ))
        balance.add_transaction(Transaction(
            amount=300.0,
            transaction_type=TransactionType.INCOME,
            description="Income 2",
            timestamp=datetime.now()
        ))

        assert balance.get_total_income() == 800.0

    def test_total_expenses_calculation(self):
        """Test calculation of total expenses."""
        balance = Balance(initial_balance=1000.0)

        balance.add_transaction(Transaction(
            amount=200.0,
            transaction_type=TransactionType.EXPENSE,
            description="Expense 1",
            timestamp=datetime.now()
        ))
        balance.add_transaction(Transaction(
            amount=150.0,
            transaction_type=TransactionType.EXPENSE,
            description="Expense 2",
            timestamp=datetime.now()
        ))

        assert balance.get_total_expenses() == 350.0


# ==================================================================
# OBSERVER TESTS
# ==================================================================

class TestObservers:
    """Test cases for Observer pattern implementation."""

    @pytest.fixture(autouse=True)
    def cleanup(self):
        """Reset singleton before each test."""
        Balance.reset_singleton()
        yield
        Balance.reset_singleton()

    def test_observer_registration(self):
        """Test observer registration."""
        balance = Balance(initial_balance=1000.0)
        observer = PrintBalanceObserver()

        balance.register_observer(observer)
        assert observer in balance._observers

    def test_observer_notification(self):
        """Test that observers are notified on transaction."""
        balance = Balance(initial_balance=1000.0)

        # Create a test observer
        class TestObserver(BalanceObserver):
            def __init__(self):
                self.called = False
                self.balance = None

            def update(self, balance, transaction=None):
                self.called = True
                self.balance = balance

        observer = TestObserver()
        balance.register_observer(observer)

        tx = Transaction(
            amount=100.0,
            transaction_type=TransactionType.INCOME,
            description="Test",
            timestamp=datetime.now()
        )

        balance.add_transaction(tx)
        assert observer.called
        assert observer.balance == 1100.0

    def test_low_balance_alert(self):
        """Test low balance alert observer."""
        balance = Balance(initial_balance=500.0)
        alert_observer = LowBalanceAlertObserver(threshold=200.0)
        balance.register_observer(alert_observer)

        # Add expense that triggers alert
        tx = Transaction(
            amount=400.0,
            transaction_type=TransactionType.EXPENSE,
            description="Large expense",
            timestamp=datetime.now()
        )

        balance.add_transaction(tx)
        # Alert should have been triggered
        assert balance.get_balance() == 100.0

    def test_category_tracker_observer(self):
        """Test category tracker observer."""
        balance = Balance(initial_balance=1000.0)
        tracker = CategoryTrackerObserver()
        balance.register_observer(tracker)

        balance.add_transaction(Transaction(
            amount=500.0,
            transaction_type=TransactionType.INCOME,
            description="Freelance",
            timestamp=datetime.now(),
            category="Freelance"
        ))

        balance.add_transaction(Transaction(
            amount=100.0,
            transaction_type=TransactionType.EXPENSE,
            description="Office supplies",
            timestamp=datetime.now(),
            category="Business"
        ))

        assert "Freelance" in tracker.categories
        assert tracker.categories["Freelance"]["income"] == 500.0
        assert "Business" in tracker.categories
        assert tracker.categories["Business"]["expense"] == 100.0


# ==================================================================
# ADAPTER TESTS
# ==================================================================

class TestAdapter:
    """Test cases for Adapter pattern implementation."""

    def test_adapt_freelance_income(self):
        """Test adapting external freelance income."""
        external = ExternalFreelanceIncome(
            invoice_id="INV001",
            client_name="Client Corp",
            project_name="Project A",
            amount=2000.0,
            invoice_date=datetime.now(),
            platform="Upwork"
        )

        transaction = TransactionAdapter.adapt_freelance_income(external)

        assert transaction.amount == 2000.0
        assert transaction.transaction_type == TransactionType.INCOME
        assert "Project A" in transaction.description
        assert "Client Corp" in transaction.description

    def test_adapt_external_expense(self):
        """Test adapting external expense."""
        external = ExternalExpense(
            transaction_id="EXP001",
            vendor_name="Vendor Inc",
            amount=150.0,
            date=datetime.now(),
            tax_category="Business"
        )

        transaction = TransactionAdapter.adapt_external_expense(external)

        assert transaction.amount == 150.0
        assert transaction.transaction_type == TransactionType.EXPENSE
        assert "Vendor Inc" in transaction.description

    def test_adapt_multiple_incomes(self):
        """Test adapting multiple external incomes."""
        incomes = [
            ExternalFreelanceIncome(
                invoice_id="INV001",
                client_name="Client1",
                project_name="Project1",
                amount=1000.0,
                invoice_date=datetime.now(),
                platform="Upwork"
            ),
            ExternalFreelanceIncome(
                invoice_id="INV002",
                client_name="Client2",
                project_name="Project2",
                amount=1500.0,
                invoice_date=datetime.now(),
                platform="Fiverr"
            ),
        ]

        transactions = TransactionAdapter.adapt_multiple_freelance_incomes(incomes)
        assert len(transactions) == 2
        assert transactions[0].amount == 1000.0
        assert transactions[1].amount == 1500.0

    def test_api_adapter_from_dict(self):
        """Test adapting API response data."""
        api_data = {
            "amount": 500.0,
            "type": "income",
            "description": "API income",
            "timestamp": datetime.now().isoformat(),
            "category": "API"
        }

        transaction = APITransactionAdapter.from_dict(api_data)
        assert transaction.amount == 500.0
        assert transaction.transaction_type == TransactionType.INCOME
        assert transaction.description == "API income"

    def test_api_adapter_missing_fields(self):
        """Test that API adapter requires all fields."""
        incomplete_data = {
            "amount": 100.0,
            "type": "income"
            # Missing description and timestamp
        }

        with pytest.raises(ValueError):
            APITransactionAdapter.from_dict(incomplete_data)


# ==================================================================
# STRATEGY TESTS
# ==================================================================

class TestBudgetingStrategies:
    """Test cases for Strategy pattern budgeting strategies."""

    def test_fifty_thirty_twenty_strategy(self):
        """Test 50/30/20 budgeting strategy."""
        strategy = FiftyThirtyTwentyStrategy()
        budget = strategy.calculate_budget(10000.0)

        assert budget["needs"].percentage == 50
        assert budget["needs"].amount == 5000.0
        assert budget["wants"].percentage == 30
        assert budget["wants"].amount == 3000.0
        assert budget["savings"].percentage == 20
        assert budget["savings"].amount == 2000.0

    def test_zero_based_strategy(self):
        """Test zero-based budgeting strategy."""
        strategy = ZeroBasedBudgetingStrategy()
        budget = strategy.calculate_budget(10000.0)

        total = sum(alloc.amount for alloc in budget.values())
        assert abs(total - 10000.0) < 0.01  # Account for float precision

    def test_freelancer_strategy(self):
        """Test freelancer budgeting strategy."""
        strategy = FreelancerBudgetingStrategy()
        budget = strategy.calculate_budget(10000.0)

        assert budget["taxes"].percentage == 20
        assert budget["business_expenses"].percentage == 30
        assert budget["living_expenses"].percentage == 25

    def test_budget_planner_strategy_switching(self):
        """Test switching strategies in budget planner."""
        strategy1 = FiftyThirtyTwentyStrategy()
        planner = BudgetPlanner(strategy1, 5000.0)

        budget1 = planner.plan_budget()
        assert len(budget1) == 3  # 50/30/20 has 3 categories

        strategy2 = ZeroBasedBudgetingStrategy()
        planner.set_strategy(strategy2)

        budget2 = planner.plan_budget()
        assert len(budget2) == 7  # Zero-based has 7 categories

    def test_budget_planner_negative_income(self):
        """Test that budget planner rejects negative income."""
        strategy = FiftyThirtyTwentyStrategy()
        planner = BudgetPlanner(strategy, 1000.0)

        with pytest.raises(ValueError):
            planner.set_monthly_income(-500.0)

    def test_budget_planner_planning_without_income(self):
        """Test that budget planning requires income."""
        strategy = FiftyThirtyTwentyStrategy()
        planner = BudgetPlanner(strategy, 0.0)

        with pytest.raises(ValueError):
            planner.plan_budget()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
