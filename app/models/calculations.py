# TODO: gross/net annual income and yield formulas
from decimal import Decimal

from .entities import PropertyInput, Expense, YieldResult

def is_counted(expense: Expense) -> bool:
    return not expense.is_optional or expense.included

def calculate(property_input: PropertyInput) -> YieldResult:

    included_expenses = [e for e in property_input.expenses if is_counted(e)]
    exluded_expenses = [e for e in property_input.expenses if not is_counted(e)]    

    gross_annual_income = property_input.monthly_rent * 12
    expenses = sum((e.amount for e in included_expenses), Decimal(0))
    net_annual_income = gross_annual_income - expenses

    gross_yield = (gross_annual_income / property_input.purchase_price) * 100
    annual_net_yield = (net_annual_income / property_input.purchase_price) * 100

    return YieldResult(
        monthly_rent = property_input.monthly_rent,
        purchase_price = property_input.purchase_price,
        annual_gross_income = gross_annual_income,
        annual_expenses = expenses,
        annual_net_income = net_annual_income,
        annual_gross_yield = gross_yield,
        annual_net_yield = annual_net_yield,
        included_expenses = tuple(included_expenses),
        excluded_expenses = tuple(exluded_expenses),
    )

    