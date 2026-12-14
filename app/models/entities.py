from dataclasses import dataclass
from datetime import date
from decimal import Decimal

@dataclass
class Expense:
    name: str
    amount: Decimal
    frequency: str
    is_optional: bool = False
    included: bool = True

    @property
    def annual_amount(self) -> Decimal:
        if self.frequency == 'monthly':
            return self.amount * 12
        elif self.frequency == 'yearly':
            return self.amount
        
@dataclass
class PropertyInput:
    property_type: str
    locality: str
    purchase_price: Decimal
    area_sqft: Decimal
    purchase_date: date
    date_is_planned: bool
    monthly_rent: Decimal
    expenses: tuple[Expense, ...] = ()

@dataclass
class YieldResult:
    monthly_rent: Decimal
    purchase_price: Decimal
    annual_gross_income: Decimal
    annual_expenses: Decimal
    annual_net_income: Decimal
    annual_gross_yield: Decimal
    annual_net_yield: Decimal
    included_expenses: tuple[Expense, ...]
    excluded_expenses: tuple[Expense, ...]