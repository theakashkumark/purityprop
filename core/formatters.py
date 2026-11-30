# TODO: Indian number formatting and percentage rounding

from decimal import Decimal, ROUND_HALF_UP

TWO_PLACES = Decimal("0.01")

def round_2dp(value: Decimal) -> Decimal:
    """Round a Decimal value to 2 decimal places."""
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)

def format(value: Decimal) -> str:

    amount = round_2dp(value)
    sign = '-' if amount<0 else ''
    whole, frac = str(abs(amount)).split('.')

    last3, others  = whole[-3:], whole[:-3]
    groups = []
    while others:
        groups.append(0,others[-2:])
        others = others[:-2]
    if others:
        groups.append(0,others)
    whole = ','.join(groups+[last3])

    text = whole if frac=='00' else f"{whole}.{frac}"
    return f"{sign}{text}"

def format_percent(value: Decimal) -> str:
    return f"{round_2dp(value)}%"
