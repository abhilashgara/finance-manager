"""
Personal Finance Manager Application.

Demonstrates design patterns:
- Singleton: Balance management
- Adapter: External transaction conversion
- Observer: Balance notifications and tracking
- Strategy: Budget planning strategies
"""

from datetime import datetime, timedelta
from finance_manager.balance import Balance
from finance_manager.transaction import Transaction, TransactionType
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
    BudgetPlanner,
    FiftyThirtyTwentyStrategy,
    ZeroBasedBudgetingStrategy,
    FreelancerBudgetingStrategy,
)


def print_header(title: str) -> None:
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def main():
    """Main application demonstrating all design patterns."""

    print_header("PERSONAL FINANCE MANAGER - DESIGN PATTERNS DEMO")

    # ==================================================================
    # 1. SINGLETON PATTERN - Create/Get Balance Instance
    # ==================================================================
    print_header("1. SINGLETON PATTERN - Balance Management")
    print("Creating balance with Singleton pattern...")

    # First instance
    balance1 = Balance(initial_balance=5000.0)
    print(f"✓ Balance instance created: {balance1}")

    # Trying to create "another" instance returns the same one
    balance2 = Balance(initial_balance=10000.0)
    print(f"✓ Second 'instance' (same object): {id(balance1) == id(balance2)}")
    print(f"  Balance1 ID: {id(balance1)}, Balance2 ID: {id(balance2)}")
    print(f"  Current Balance: ${balance2.get_balance():.2f}")

    # ==================================================================
    # 2. OBSERVER PATTERN - Register Observers
    # ==================================================================
    print_header("2. OBSERVER PATTERN - Balance Notifications")
    print("Registering observers for balance changes...")

    # Create and register observers
    low_balance_observer = LowBalanceAlertObserver(threshold=1000.0)
    print_balance_observer = PrintBalanceObserver(verbose=True)
    category_tracker = CategoryTrackerObserver()

    balance1.register_observer(low_balance_observer)
    balance1.register_observer(print_balance_observer)
    balance1.register_observer(category_tracker)

    print("✓ Observers registered:")
    print("  - LowBalanceAlertObserver (threshold: $1000.00)")
    print("  - PrintBalanceObserver (verbose)")
    print("  - CategoryTrackerObserver")

    # ==================================================================
    # 3. ADAPTER PATTERN - Convert External Data
    # ==================================================================
    print_header("3. ADAPTER PATTERN - External Transaction Conversion")

    # Create external freelance income
    print("Converting external freelance income...")
    freelance_income1 = ExternalFreelanceIncome(
        invoice_id="UPW-2024-001",
        client_name="Acme Corporation",
        project_name="Website Redesign",
        amount=2500.0,
        invoice_date=datetime.now(),
        platform="Upwork"
    )

    freelance_income2 = ExternalFreelanceIncome(
        invoice_id="FIV-2024-042",
        client_name="StartUp XYZ",
        project_name="Mobile App Development",
        amount=1800.0,
        invoice_date=datetime.now() - timedelta(days=5),
        platform="Fiverr"
    )

    # Adapt external data to internal format
    transaction1 = TransactionAdapter.adapt_freelance_income(freelance_income1)
    transaction2 = TransactionAdapter.adapt_freelance_income(freelance_income2)

    print(f"✓ Adapted transaction 1: {transaction1}")
    print(f"✓ Adapted transaction 2: {transaction2}")

    # Add transactions (triggers observer notifications)
    print("\nApplying transactions to balance...")
    balance1.add_transaction(transaction1)
    balance1.add_transaction(transaction2)

    # ==================================================================
    # Adapter for External Expenses
    # ==================================================================
    print_header("3B. ADAPTER - External Expense Conversion")

    external_expenses = [
        ExternalExpense(
            transaction_id="EXP-001",
            vendor_name="Office Supplies Inc.",
            amount=250.0,
            date=datetime.now(),
            tax_category="Business Expense"
        ),
        ExternalExpense(
            transaction_id="EXP-002",
            vendor_name="Internet Provider",
            amount=79.99,
            date=datetime.now() - timedelta(days=1),
            tax_category="Business Expense"
        ),
        ExternalExpense(
            transaction_id="EXP-003",
            vendor_name="Coffee Shop",
            amount=45.0,
            date=datetime.now(),
            tax_category="Meals & Entertainment"
        ),
    ]

    print("Converting external expenses...")
    expense_transactions = TransactionAdapter.adapt_multiple_expenses(external_expenses)

    for expense_tx in expense_transactions:
        print(f"✓ {expense_tx}")
        balance1.add_transaction(expense_tx)

    # ==================================================================
    # Adapter for API Data
    # ==================================================================
    print_header("3C. ADAPTER - API Response Conversion")

    print("Converting API response data...")
    api_data = {
        "amount": 500.0,
        "type": "expense",
        "description": "Monthly office rent",
        "timestamp": datetime.now().isoformat(),
        "category": "Housing"
    }

    api_transaction = APITransactionAdapter.from_dict(api_data)
    print(f"✓ Converted API data: {api_transaction}")
    balance1.add_transaction(api_transaction)

    # ==================================================================
    # 4. STRATEGY PATTERN - Budget Planning
    # ==================================================================
    print_header("4. STRATEGY PATTERN - Budget Planning")

    # Create budget planners with different strategies
    monthly_income = 5000.0

    print(f"Planning budgets for monthly income: ${monthly_income:.2f}\n")

    # Strategy 1: 50/30/20
    strategy_50_30_20 = FiftyThirtyTwentyStrategy()
    planner_50_30_20 = BudgetPlanner(strategy_50_30_20, monthly_income)
    planner_50_30_20.print_budget_plan()

    # Strategy 2: Zero-Based
    strategy_zero_based = ZeroBasedBudgetingStrategy()
    planner_zero_based = BudgetPlanner(strategy_zero_based, monthly_income)
    planner_zero_based.print_budget_plan()

    # Strategy 3: Freelancer-Optimized
    strategy_freelancer = FreelancerBudgetingStrategy()
    planner_freelancer = BudgetPlanner(strategy_freelancer, monthly_income)
    planner_freelancer.print_budget_plan()

    # ==================================================================
    # Demonstrate Strategy Switching
    # ==================================================================
    print_header("4B. STRATEGY - Dynamic Strategy Switching")

    print("Starting with 50/30/20 strategy...")
    current_planner = BudgetPlanner(strategy_50_30_20, monthly_income)

    print("\nSwitching to Freelancer strategy...")
    current_planner.set_strategy(strategy_freelancer)
    current_planner.print_budget_plan()

    # ==================================================================
    # Final Summary
    # ==================================================================
    print_header("FINAL FINANCIAL SUMMARY")

    print(f"Current Balance: ${balance1.get_balance():.2f}")
    print(f"Total Income: ${balance1.get_total_income():.2f}")
    print(f"Total Expenses: ${balance1.get_total_expenses():.2f}")

    # Show category breakdown
    print(category_tracker.get_category_summary())

    # Show transaction history
    print("\n📜 Transaction History:")
    for idx, tx in enumerate(balance1.get_transaction_history(), 1):
        print(f"  {idx}. {tx}")

    # ==================================================================
    # Demonstrate Low Balance Alert
    # ==================================================================
    print_header("LOW BALANCE ALERT DEMONSTRATION")

    # Create a new balance for demo (using reset)
    Balance.reset_singleton()
    demo_balance = Balance(initial_balance=500.0)

    alert_observer = LowBalanceAlertObserver(threshold=200.0)
    demo_balance.register_observer(alert_observer)

    print("Starting demo balance: $500.00")
    print("Low balance threshold: $200.00\n")

    # Create expense that triggers alert
    large_expense = Transaction(
        amount=400.0,
        transaction_type=TransactionType.EXPENSE,
        description="Emergency car repair",
        timestamp=datetime.now(),
        category="Transportation"
    )

    print("Applying $400 expense...")
    demo_balance.add_transaction(large_expense)
    print(f"Remaining balance: ${demo_balance.get_balance():.2f}")

    # ==================================================================
    print_header("✅ DESIGN PATTERNS DEMO COMPLETE")
    print("""
Patterns Demonstrated:
  1. SINGLETON - Single Balance instance across application
  2. ADAPTER - Convert external formats to internal Transaction format
  3. OBSERVER - Balance notifications and event handling
  4. STRATEGY - Flexible budget planning with different algorithms

Key Takeaways:
  ✓ Singleton ensures consistent state management
  ✓ Adapter bridges incompatible interfaces
  ✓ Observer enables event-driven architecture
  ✓ Strategy allows algorithm selection at runtime
    """)


if __name__ == "__main__":
    main()
