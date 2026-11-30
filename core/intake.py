from .models import PropertyInput
from .validators import PROPERTY_TYPES, FREQUENCIES, parse_text, parse_decimal, parse_date, parse_expense, parse_bool, ValidationError

def build_property_input(data: dict) -> PropertyInput:
    errors = {}

    property_type = parse_text(data.get("property_type"), "property_type", errors, PROPERTY_TYPES)
    location = parse_text(data.get("location"), "location", errors)
    price = parse_decimal(data.get("price"), "price", errors, must_be_positive=True)
    area_sqft = parse_decimal(data.get("area_sqft"), "area_sqft", errors, must_be_positive=True)
    purchase_date = parse_date(data.get("purchase_date"), "purchase_date", errors)
    date_is_planned = parse_bool(data.get("date_is_planned"))
    rent = parse_decimal(data.get("rent"), "rent", errors, must_be_positive=False)

    expenses = []
    for i,item in enumerate(data.get("expenses") or []):
        expense = parse_expense(item, i, errors)
        if expense is not None:
            expenses.append(expense)

    if errors:
        raise ValidationError(errors)

    return PropertyInput(
        property_type=property_type,
        location=location,
        purchase_price=price,
        area_sqft=area_sqft,
        purchase_date=purchase_date,
        date_is_planned=date_is_planned,
        monthly_rent=rent,
        expenses=tuple(expenses)
    )