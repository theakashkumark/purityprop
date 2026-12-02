from decimal import Decimal

from app.controllers.intake import build_property_input
from app.controllers.validators import ValidationError
from app.models.calculations import calculate
from app.views.formatters import describe_formulas

raw = {
    "property_type": "Apartment",
    "location": "Chennai",
    "purchase_price": "50,00,00",
    "area_sqft": "1000",
    "purchase_date": "2027-01-15",
    "date_is_planned": True,
    "monthly_rent": "25000",
    "expenses": [
        {"name": "Maintenance", "amount": "30000", "frequency": "yearly"},
        {"name": "Property tax", "amount": "12000", "frequency": "yearly"},
        {"name": "Insurance", "amount": "6000", "frequency": "yearly"},
        {"name": "Management", "amount": "12000", "frequency": "yearly",
         "is_optional": True, "included": True},
    ],
}

try:
    prop = build_property_input(raw)
    result = calculate(prop)
    formulas = describe_formulas(result)
    for value in formulas.values():
        print(value)
except ValidationError as e:
    print(e.errors)
