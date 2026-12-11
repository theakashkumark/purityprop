# TODO: Indian number formatting and percentage rounding

from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timedelta, timezone
from ..models.entities import YieldResult 

TWO_PLACES = Decimal("0.01")
IST = timezone(timedelta(hours=5, minutes=30))

def round_2dp(value: Decimal) -> Decimal:
    """Round a Decimal value to 2 decimal places."""
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)

def format_currency(value: Decimal) -> str:

    amount = round_2dp(value)
    sign = '-' if amount<0 else ''
    whole, frac = str(abs(amount)).split('.')

    last3, others  = whole[-3:], whole[:-3]
    groups = []
    while others:
        groups.insert(0,others[-2:])
        others = others[:-2]
    if others:
        groups.insert(0,others)
    whole = ','.join(groups+[last3])

    text = whole if frac=='00' else f"{whole}.{frac}"
    return f"{sign}{text}"

def format_percent(value: Decimal) -> str:
    return f"{round_2dp(value)}%"

def describe_formulas(r: YieldResult) -> dict[str, str]:
    price = format_currency(r.purchase_price)
    return {
        "gross_income": (
            f"Annual gross income = monthly rent × 12 = "
            f"{format_currency(r.monthly_rent)} × 12 = {format_currency(r.annual_gross_income)}"
        ),
        "gross_yield": (
            f"Gross yield = annual gross income ÷ purchase price × 100 = "
            f"{format_currency(r.annual_gross_income)} ÷ {price} × 100 = {format_percent(r.annual_gross_yield)}"
        ),
        "net_income": (
            f"Annual net income = annual gross income − annual expenses = "
            f"{format_currency(r.annual_gross_income)} − {format_currency(r.annual_expenses)} "
            f"= {format_currency(r.annual_net_income)}"
        ),
        "annual_net_yield": (
            f"Net yield = annual net income ÷ purchase price × 100 = "
            f"{format_currency(r.annual_net_income)} ÷ {price} × 100 = {format_percent(r.annual_net_yield)}"
        ),
    }

def format_timestamp(iso_text: str) ->str:
    return datetime.fromisoformat(iso_text).astimezone(IST).strftime("%d %b %Y, %I:%M %p")