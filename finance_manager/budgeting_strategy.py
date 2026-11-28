"""Strategy pattern implementation for budget planning strategies."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict


@dataclass
class BudgetAllocation:
    """
    Represents a budget allocation plan.

    Attributes:
        category: Category name
        percentage: Percentage of income to allocate
        amount: Actual dollar amount
    """
    category: str
    percentage: float
    amount: float

    def __str__(self) -> str:
        return f"{self.category}: {self.percentage}% (${self.amount:.2f})"


class BudgetingStrategy(ABC):
    """
    Abstract base class for budgeting strategies.

    Implements the Strategy pattern to allow different budget allocation approaches.
    Each strategy defines how to allocate income across spending categories.
    """

    @abstractmethod
    def calculate_budget(self, monthly_income: float) -> Dict[str, BudgetAllocation]:
        """
        Calculate budget allocation for given monthly income.

        Args:
            monthly_income: Monthly income amount

        Returns:
            Dictionary mapping category names to BudgetAllocation objects

        Raises:
            ValueError: If income is invalid
        """
        pass

    @abstractmethod
    def get_name(self) -> str:
        """Get the name of this budgeting strategy."""
        pass

    @abstractmethod
    def get_description(self) -> str:
        """Get a description of this budgeting strategy."""
        pass


class FiftyThirtyTwentyStrategy(BudgetingStrategy):
    """
    50/30/20 budgeting strategy.

    Allocates budget as:
    - 50% for needs (housing, food, utilities, etc.)
    - 30% for wants (entertainment, dining out, etc.)
    - 20% for savings/debt repayment

    This is a popular budgeting rule suitable for many budgets.
    """

    def calculate_budget(self, monthly_income: float) -> Dict[str, BudgetAllocation]:
        """Calculate 50/30/20 budget allocation."""
        if monthly_income < 0:
            raise ValueError(f"Monthly income cannot be negative, got {monthly_income}")

        return {
            "needs": BudgetAllocation(
                category="Needs",
                percentage=50,
                amount=monthly_income * 0.5
            ),
            "wants": BudgetAllocation(
                category="Wants",
                percentage=30,
                amount=monthly_income * 0.3
            ),
            "savings": BudgetAllocation(
                category="Savings/Debt",
                percentage=20,
                amount=monthly_income * 0.2
            ),
        }

    def get_name(self) -> str:
        return "50/30/20 Rule"

    def get_description(self) -> str:
        return (
            "Allocates 50% to needs, 30% to wants, and 20% to savings. "
            "Best for balanced budgets with stable income."
        )


class ZeroBasedBudgetingStrategy(BudgetingStrategy):
    """
    Zero-based budgeting strategy.

    Every dollar of income is allocated to a specific purpose,
    so income minus expenses equals zero.

    This strategy requires detailed planning but maximizes efficiency.
    """

    def calculate_budget(self, monthly_income: float) -> Dict[str, BudgetAllocation]:
        """
        Calculate zero-based budget allocation.

        Returns a detailed budget with more categories.
        """
        if monthly_income < 0:
            raise ValueError(f"Monthly income cannot be negative, got {monthly_income}")

        return {
            "housing": BudgetAllocation(
                category="Housing",
                percentage=25,
                amount=monthly_income * 0.25
            ),
            "food": BudgetAllocation(
                category="Food",
                percentage=15,
                amount=monthly_income * 0.15
            ),
            "transportation": BudgetAllocation(
                category="Transportation",
                percentage=15,
                amount=monthly_income * 0.15
            ),
            "utilities": BudgetAllocation(
                category="Utilities",
                percentage=10,
                amount=monthly_income * 0.10
            ),
            "entertainment": BudgetAllocation(
                category="Entertainment",
                percentage=10,
                amount=monthly_income * 0.10
            ),
            "savings": BudgetAllocation(
                category="Savings",
                percentage=15,
                amount=monthly_income * 0.15
            ),
            "emergency": BudgetAllocation(
                category="Emergency Fund",
                percentage=10,
                amount=monthly_income * 0.10
            ),
        }

    def get_name(self) -> str:
        return "Zero-Based Budgeting"

    def get_description(self) -> str:
        return (
            "Every dollar is assigned a purpose. Requires detailed tracking "
            "but ensures complete budget allocation."
        )


class FreelancerBudgetingStrategy(BudgetingStrategy):
    """
    Specialized budgeting strategy for freelancers/gig workers.

    Accounts for variable income and additional expenses common to freelancing:
    - 20% for taxes (variable income)
    - 30% for business expenses
    - 25% for living expenses
    - 15% for savings/buffer
    - 10% for discretionary spending
    """

    def calculate_budget(self, monthly_income: float) -> Dict[str, BudgetAllocation]:
        """Calculate freelancer-optimized budget allocation."""
        if monthly_income < 0:
            raise ValueError(f"Monthly income cannot be negative, got {monthly_income}")

        return {
            "taxes": BudgetAllocation(
                category="Taxes Reserve",
                percentage=20,
                amount=monthly_income * 0.20
            ),
            "business_expenses": BudgetAllocation(
                category="Business Expenses",
                percentage=30,
                amount=monthly_income * 0.30
            ),
            "living_expenses": BudgetAllocation(
                category="Living Expenses",
                percentage=25,
                amount=monthly_income * 0.25
            ),
            "savings_buffer": BudgetAllocation(
                category="Savings/Income Buffer",
                percentage=15,
                amount=monthly_income * 0.15
            ),
            "discretionary": BudgetAllocation(
                category="Discretionary",
                percentage=10,
                amount=monthly_income * 0.10
            ),
        }

    def get_name(self) -> str:
        return "Freelancer Budgeting"

    def get_description(self) -> str:
        return (
            "Optimized for variable freelance income. Reserves for taxes, "
            "business expenses, and income buffer. Ideal for gig workers."
        )


class BudgetPlanner:
    """
    Uses Strategy pattern to apply different budgeting strategies.

    Allows clients to choose and switch between budgeting strategies dynamically.

    Attributes:
        strategy: The current budgeting strategy
        monthly_income: Planned monthly income
    """

    def __init__(
        self,
        strategy: BudgetingStrategy,
        monthly_income: float = 0.0
    ):
        """
        Initialize budget planner with a strategy.

        Args:
            strategy: Budgeting strategy to use
            monthly_income: Initial monthly income estimate
        """
        self.strategy = strategy
        self.monthly_income = monthly_income

    def set_strategy(self, strategy: BudgetingStrategy) -> None:
        """
        Switch to a different budgeting strategy.

        Args:
            strategy: New strategy to use
        """
        self.strategy = strategy
        print(f"Budget strategy changed to: {self.strategy.get_name()}")

    def set_monthly_income(self, income: float) -> None:
        """
        Set the planned monthly income.

        Args:
            income: Monthly income amount
        """
        if income < 0:
            raise ValueError(f"Income cannot be negative, got {income}")
        self.monthly_income = income

    def plan_budget(self) -> Dict[str, BudgetAllocation]:
        """
        Generate budget plan using current strategy.

        Returns:
            Dictionary of budget allocations
        """
        if self.monthly_income <= 0:
            raise ValueError("Monthly income must be set and positive before planning")

        return self.strategy.calculate_budget(self.monthly_income)

    def print_budget_plan(self) -> None:
        """Print a formatted budget plan."""
        budget = self.plan_budget()

        print(f"\n📋 Budget Plan: {self.strategy.get_name()}")
        print(f"Monthly Income: ${self.monthly_income:.2f}")
        print("-" * 50)
        print(self.strategy.get_description())
        print("-" * 50)

        total = 0.0
        for allocation in budget.values():
            print(f"  {allocation}")
            total += allocation.amount

        print("-" * 50)
        print(f"Total Allocated: ${total:.2f}")
