from ..models.entities import YieldResult
from .formatters import format_currency, format_percent, round_2dp

PALETTE = ["#1f5fbf", "#2e7d32", "#f9a825", "#c62828", "#6a1b9a", "#00838f", "#ef6c00", "#455a64"]


def yield_bar(r: YieldResult) -> dict:
    """Horizontal bar: gross vs net yield. Floats only here, at the display edge."""
    gross, net = r.annual_gross_yield, r.annual_net_yield
    return {
        "labels": [f"Gross yield ({format_percent(gross)})", f"Net yield ({format_percent(net)})"],
        "data": [float(round_2dp(gross)), float(round_2dp(net))],
        "colors": ["#1f5fbf", "#2e7d32" if net >= 0 else "#c62828"],
    }


def expense_donut(r: YieldResult) -> dict:
    """Donut: share of each counted expense in the annual total."""
    items = [e for e in r.included_expenses if e.annual_amount > 0]
    items.sort(key=lambda e: e.annual_amount, reverse=True)
    return {
        "labels": [f"{e.name} ({format_currency(e.annual_amount)})" for e in items],
        "data": [float(e.annual_amount) for e in items],
        "colors": [PALETTE[i % len(PALETTE)] for i in range(len(items))],
    }


def build_charts(r: YieldResult) -> dict:
    return {"yields": yield_bar(r), "expenses": expense_donut(r)}