"""
Checks calculate() against answers worked out BY HAND (calculator / paper).
The expected numbers below were NOT produced by this program, so a pass means
the code agrees with independent arithmetic.

Run from the project root:  python check_calculations.py
"""
import sys
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, DivisionByZero

from app.models.calculations import calculate
from app.models.entities import Expense, PropertyInput

passed = failed = 0


def check(label, actual, expected):
    global passed, failed
    if actual == expected:
        passed += 1
        print(f"  [PASS] {label}")
    else:
        failed += 1
        print(f"  [FAIL] {label}: got {actual!r}, expected {expected!r}")


def pct2(value):
    """Yield rounded to 2 decimals, half-up, as shown to the user."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def make(rent, price, expenses=()):
    return PropertyInput(
        property_type="Apartment", locality="Hand-check example",
        purchase_price=Decimal(price), area_sqft=Decimal("1000"),
        purchase_date=date(2027, 1, 1), date_is_planned=True,
        monthly_rent=Decimal(rent), expenses=tuple(expenses),
    )


def exp(name, amount, frequency="yearly", optional=False, included=True):
    return Expense(name, Decimal(amount), frequency, optional, included)


# ------------------------------------------------------------------
print("\nExample 1: the assignment's own sample")
# gross = 25,000 x 12 = 3,00,000 ; expenses = 30,000 + 12,000 + 6,000 + 12,000 = 60,000
# net = 3,00,000 - 60,000 = 2,40,000
# gross yield = 3,00,000 / 50,00,000 x 100 = 6.00% ; net yield = 2,40,000 / 50,00,000 x 100 = 4.80%
r = calculate(make("25000", "5000000", [
    exp("Maintenance", "30000"), exp("Property tax", "12000"),
    exp("Insurance", "6000"), exp("Management", "12000"),
]))
check("annual gross income", r.annual_gross_income, Decimal("300000"))
check("annual expenses", r.annual_expenses, Decimal("60000"))
check("annual net income", r.annual_net_income, Decimal("240000"))
check("gross yield", pct2(r.annual_gross_yield), Decimal("6.00"))
check("net yield", pct2(r.annual_net_yield), Decimal("4.80"))

# ------------------------------------------------------------------
print("\nExample 2: a monthly expense (must be multiplied by 12)")
# rent 18,500/month, price 42,00,000, maintenance 8,400/month
# gross = 18,500 x 12 = 2,22,000 ; expenses = 8,400 x 12 = 1,00,800 ; net = 1,21,200
# gross yield = 2,22,000 / 42,00,000 = 5.2857% ; net yield = 1,21,200 / 42,00,000 = 2.8857%
r = calculate(make("18500", "4200000", [exp("Maintenance", "8400", "monthly")]))
check("annual gross income", r.annual_gross_income, Decimal("222000"))
check("annual expenses", r.annual_expenses, Decimal("100800"))
check("annual net income", r.annual_net_income, Decimal("121200"))
check("gross yield", pct2(r.annual_gross_yield), Decimal("5.29"))
check("net yield", pct2(r.annual_net_yield), Decimal("2.89"))

# ------------------------------------------------------------------
print("\nExample 3: mixed monthly/yearly, with an optional expense switched OFF then ON")
# rent 40,000, price 80,00,000
# counted expenses: maintenance 2,500/month = 30,000 ; property tax 18,000 ; insurance 9,000  -> 57,000
# optional management: 5,000/month = 60,000 a year
# gross = 40,000 x 12 = 4,80,000 -> 4,80,000 / 80,00,000 = 6.00%
# OFF: net = 4,80,000 - 57,000 = 4,23,000 -> 5.2875% -> 5.29 (half up)
# ON : expenses = 57,000 + 60,000 = 1,17,000 ; net = 3,63,000 -> 4.5375% -> 4.54 (half up)
base = [exp("Maintenance", "2500", "monthly"), exp("Property tax", "18000"), exp("Insurance", "9000")]
off = calculate(make("40000", "8000000", base + [exp("Management", "5000", "monthly", True, False)]))
on = calculate(make("40000", "8000000", base + [exp("Management", "5000", "monthly", True, True)]))
check("gross yield (same either way)", pct2(off.annual_gross_yield), Decimal("6.00"))
check("OFF: annual expenses", off.annual_expenses, Decimal("57000"))
check("OFF: annual net income", off.annual_net_income, Decimal("423000"))
check("OFF: net yield (5.2875 rounds half up)", pct2(off.annual_net_yield), Decimal("5.29"))
check("OFF: management listed as excluded", [e.name for e in off.excluded_expenses], ["Management"])
check("ON : annual expenses", on.annual_expenses, Decimal("117000"))
check("ON : annual net income", on.annual_net_income, Decimal("363000"))
check("ON : net yield (4.5375 rounds half up)", pct2(on.annual_net_yield), Decimal("4.54"))

# ------------------------------------------------------------------
print("\nExample 4: expenses larger than rent (a loss, so net yield is negative)")
# rent 25,000, price 50,00,000 ; monthly expenses 30,000 + 12,000
# gross = 3,00,000 -> 6.00% ; expenses = (30,000 + 12,000) x 12 = 5,04,000
# net = 3,00,000 - 5,04,000 = -2,04,000 ; net yield = -2,04,000 / 50,00,000 x 100 = -4.08%
r = calculate(make("25000", "5000000", [exp("Maintenance", "30000", "monthly"),
                                        exp("Property tax", "12000", "monthly")]))
check("annual expenses", r.annual_expenses, Decimal("504000"))
check("annual net income", r.annual_net_income, Decimal("-204000"))
check("gross yield is unaffected", pct2(r.annual_gross_yield), Decimal("6.00"))
check("net yield is negative", pct2(r.annual_net_yield), Decimal("-4.08"))

# ------------------------------------------------------------------
print("\nExample 5: no expenses (net must equal gross)")
# rent 15,000, price 30,00,000: gross = 1,80,000 -> 6.00% ; net = 1,80,000 -> 6.00%
r = calculate(make("15000", "3000000"))
check("annual expenses", r.annual_expenses, Decimal("0"))
check("net income equals gross income", r.annual_net_income, r.annual_gross_income)
check("net yield", pct2(r.annual_net_yield), Decimal("6.00"))

# ------------------------------------------------------------------
print("\nExample 6: awkward numbers (nothing rounds nicely)")
# rent 12,345, price 25,50,000, property tax 3,600/yr, insurance 1,150/yr
# gross = 12,345 x 12 = 1,48,140 ; yield = 1,48,140 / 25,50,000 = 5.80941% -> 5.81
# expenses = 3,600 + 1,150 = 4,750 ; net = 1,48,140 - 4,750 = 1,43,390 ; yield = 5.62314% -> 5.62
r = calculate(make("12345", "2550000", [exp("Property tax", "3600"), exp("Insurance", "1150")]))
check("annual gross income", r.annual_gross_income, Decimal("148140"))
check("annual net income", r.annual_net_income, Decimal("143390"))
check("gross yield", pct2(r.annual_gross_yield), Decimal("5.81"))
check("net yield", pct2(r.annual_net_yield), Decimal("5.62"))
# rounding belongs to display only: the stored value keeps full precision
check("full precision is kept (4 dp)", r.annual_gross_yield.quantize(Decimal("0.0001")), Decimal("5.8094"))

# ------------------------------------------------------------------
print("\nExample 7: a purchase price of zero must be refused (it is a divisor)")
try:
    calculate(make("25000", "0"))
    check("zero price raises ValueError", "no error", "ValueError")
except DivisionByZero:
    check("zero price raises ValueError", "ValueError", "ValueError")

# ------------------------------------------------------------------
print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)