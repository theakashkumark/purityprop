# TODO: input checks (price > 0, rent >= 0, ...)
from ..models.entities import Expense

from datetime import date
from decimal import Decimal, InvalidOperation

PROPERTY_TYPES = {"Apartment", "House", "Villa", "Plot", "Commercial", "Other"}
FREQUENCIES = {"monthly", "yearly"}

class ValidationError(Exception):
    def __init__(self, errors: dict[str, str]):
        self.errors = errors
        super().__init__("; ".join(f"{k}:{v}" for k,v in errors.items()))

def parse_text(value, field, errors, allowed=None):
    text = str(value if value is not None else "").strip()
    
    if not text:
        errors[field] = "Required."
        return None
    if allowed and text not in allowed:
        errors[field] = "Invalid value."
        return None
    return text

def parse_decimal(value, field, errors, must_be_positive=False):
    cleaned = str(value or "").replace(",","").replace("₹","").strip()
    if not cleaned:
        errors[field] = "Required."
        return None
    try:
        number = Decimal(cleaned)
    except InvalidOperation:
        errors[field] = "Enter a valid number."
        return None
    if not number.is_finite():
            errors[field] = "Enter a finite number."
            return None
    if must_be_positive and number <= 0:
        errors[field] = "Must be a positive number and greater than zero."
        return None
    return number

def parse_date(value, field, errors):
    if not value:
        errors[field] = "Required."
        return None
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError:
        errors[field] = "Enter a valid date in YYYY-MM-DD format."
        return None

def parse_bool(value)->bool:
    return str(value).strip().lower() in {"true", "1", "yes", "y", "t"}


def parse_expense(data, index, errors):
    prefix = f"expenses[{index}]"
    name = parse_text(data.get("name"), f"{prefix}.name", errors)
    amount = parse_decimal(data.get("amount"), f"{prefix}.amount", errors, must_be_positive=True)
    frequency = str(data.get("frequency", "yearly")).strip().lower()
    if frequency not in FREQUENCIES:
        errors[f"{prefix}.frequency"] = "Invalid frequency. Must be 'monthly' or 'yearly'."
        frequency = None
    if name is None or amount is None or frequency is None:
        return None
    return Expense(
        name=name,
        amount=amount,
        frequency=frequency,
        is_optional=parse_bool(data.get("optional", False)),
        included = parse_bool(data.get("included", True))
    )