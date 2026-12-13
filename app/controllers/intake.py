from ..models.entities import PropertyInput
from ..models.validators import PROPERTY_TYPES, FREQUENCIES, parse_text, parse_decimal, parse_date, parse_expense, parse_bool, ValidationError

def build_property_input(data: dict) -> PropertyInput:
    errors = {}

    property_type = parse_text(
        data.get("property_type"),
        "property_type", 
        errors, PROPERTY_TYPES
    )

    locality = parse_text(
        data.get("locality"), 
        "locality", 
        errors
    )

    purchase_price = parse_decimal(
        data.get("purchase_price"), 
        "purchase_price", 
        errors, 
        must_be_positive=True
    )

    area_sqft = parse_decimal(
        data.get("area_sqft"), 
        "area_sqft", 
        errors, 
        must_be_positive=True
    )
    
    purchase_date = parse_date(
        data.get("purchase_date"), 
        "purchase_date",
        errors
    )

    date_is_planned = parse_bool(
        data.get("date_is_planned")
    )
    
    monthly_rent = parse_decimal(
        data.get("monthly_rent"), 
        "monthly_rent", 
        errors, 
        must_be_positive=True
    )

    expenses = []
    for i,item in enumerate(data.get("expenses") or []):
        expense = parse_expense(item, i, errors)
        if expense is not None:
            expenses.append(expense)

    if errors:
        raise ValidationError(errors)

    return PropertyInput(
        property_type=property_type,
        locality=locality,
        purchase_price=purchase_price,
        area_sqft=area_sqft,
        purchase_date=purchase_date,
        date_is_planned=date_is_planned,
        monthly_rent=monthly_rent,
        expenses=tuple(expenses)
    )