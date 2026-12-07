# TODO: dataclasses PropertyInput, ExpenseItem, YieldResult
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

@dataclass
class Expense:
    name: str
    amount: Decimal
    frequency: str  # e.g., 'monthly', 'yearly'
    is_optional: bool = False
    included: bool = True  # Whether the expense is included in calculations

    @property
    def annual_amount(self) -> Decimal:
        """Calculate the annual amount of the expense based on its frequency."""
        if self.frequency == 'monthly':
            return self.amount * 12
        elif self.frequency == 'yearly':
            return self.amount  # Assuming yearly if not monthly
        else:
            raise ValueError("Frequency must be 'monthly' or 'yearly'")
        
@dataclass
class PropertyInput:
    property_type: str
    locality: str
    purchase_price: Decimal
    area_sqft: Decimal
    purchase_date: date
    date_is_planned: bool
    monthly_rent: Decimal
    expenses: tuple[Expense, ...] = () # A tuple of Expense objects

@dataclass
class YieldResult:
    monthly_rent: Decimal
    purchase_price: Decimal
    annual_gross_income: Decimal
    annual_expenses: Decimal
    annual_net_income: Decimal
    annual_gross_yield: Decimal
    annual_net_yield: Decimal
    included_expenses: tuple[Expense, ...] # Expenses included in the yield calculation
    excluded_expenses: tuple[Expense, ...] # Expenses excluded from the yield calculation