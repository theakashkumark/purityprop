"""Scratch check for models/database.py. Uses an in-memory DB, so no file is created."""
from decimal import Decimal

from app.controllers.intake import build_property_input
from app.models.calculations import calculate
from app.models.database import (
    connect, delete_analysis, get_analysis, init_db,
    list_analysis, save_analysis, update_analysis,
)


def check(label, actual, expected):
    if actual == expected:
        print(f"[PASS] {label}")
    else:
        print(f"[FAIL] {label}: got {actual!r}, expected {expected!r}")

raw = {
    "property_type": "Apartment",
    "locality": "Demo locality (sample data)",
    "purchase_price": "50,00,000",
    "area_sqft": "1000.5",
    "purchase_date": "2027-01-15",
    "date_is_planned": True,
    "monthly_rent": "25000.55",
    "expenses": [
        {"name": "Maintenance", "amount": "30000", "frequency": "yearly"},
        {"name": "Tax", "amount": "1000", "frequency": "monthly"},
        {"name": "Mgmt", "amount": "12000", "frequency": "yearly",
         "is_optional": True, "included": False},
    ],
}

conn = connect(":memory:")
init_db(conn)

print("--- save + load round trip ---")
prop = build_property_input(raw)
result = calculate(prop)
new_id = save_analysis(conn, prop, result, title="Test flat")
loaded, meta = get_analysis(conn, new_id)
check("loaded == original (exact Decimals, dates, bools, expenses)", loaded, prop)
check("meta title", meta["title"], "Test flat")
check("recalculated result == original", calculate(loaded), result)

print("--- list uses snapshot ---")
rows = list_analysis(conn)
check("one row", len(rows), 1)
check("snapshot gross yield == fresh calc", rows[0]["annual_gross_yield"], result.annual_gross_yield)
check("snapshot is Decimal", type(rows[0]["annual_net_yield"]), Decimal)

print("--- update ---")
raw2 = {**raw, "monthly_rent": "30000", "expenses": raw["expenses"][:1]}
prop2 = build_property_input(raw2)
check("update returns True", update_analysis(conn, new_id, prop2, calculate(prop2), title="Edited"), True)
loaded2, meta2 = get_analysis(conn, new_id)
check("rent updated", loaded2.monthly_rent, Decimal("30000"))
check("expenses replaced (3 -> 1)", len(loaded2.expenses), 1)
check("title updated", meta2["title"], "Edited")
check("created_at kept", meta2["created_at"], meta["created_at"])
check("update missing id", update_analysis(conn, 999, prop2, calculate(prop2)), False)

print("--- missing id ---")
check("get missing id", get_analysis(conn, 999), None)

print("--- delete cascades ---")
second = save_analysis(conn, prop, result)
check("two rows", len(list_analysis(conn)), 2)
check("delete returns True", delete_analysis(conn, new_id), True)
left = conn.execute("SELECT COUNT(*) FROM expenses WHERE analysis_id = ?", (new_id,)).fetchone()[0]
check("expenses of deleted analysis are gone (foreign keys ON)", left, 0)
check("other analysis untouched", len(get_analysis(conn, second)[0].expenses), 3)
check("delete missing id", delete_analysis(conn, 999), False)

print("--- atomic save: failure leaves nothing behind ---")
bad = build_property_input(raw)
object.__setattr__(bad.expenses[0], "frequency", "weekly")   # violates the CHECK constraint
before = len(list_analysis(conn))
try:
    save_analysis(conn, bad, result)
except Exception as e:
    print("[PASS] save failed as expected:", type(e).__name__)
check("no half-saved analysis", len(list_analysis(conn)), before)