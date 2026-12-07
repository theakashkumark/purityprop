from fpdf import FPDF

from ..models.entities import PropertyInput, YieldResult
from .contents import CALC_PERIOD, DISCLAIMER, LIMITATIONS
from .formatters import describe_formulas, format_currency as format_inr, format_percent


def _safe(text: str) -> str:
    """Built-in PDF fonts are latin-1 only, so swap symbols they can't draw."""
    text = text.replace("₹", "Rs. ").replace("−", "-")
    return text.encode("latin-1", "replace").decode("latin-1")


class _Pdf(FPDF):
    def line_text(self, text, size=10, bold=False, h=6):
        self.set_font("Helvetica", "B" if bold else "", size)
        self.multi_cell(0, h, _safe(text), new_x="LMARGIN", new_y="NEXT")

    def heading(self, text):
        self.ln(3)
        self.line_text(text, size=12, bold=True, h=8)


def build_pdf(prop: PropertyInput, r: YieldResult, is_demo: bool = False) -> bytes:
    pdf = _Pdf()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.line_text("Property Investment Summary", size=16, bold=True, h=10)
    if is_demo:
        pdf.line_text("DEMO / SAMPLE DATA - not real market data", bold=True)

    pdf.heading("Property details (user-entered)")
    date_label = "Planned purchase date" if prop.date_is_planned else "Purchase date"
    pdf.line_text(
        f"Type: {prop.property_type}\n"
        f"Locality: {prop.locality}\n"
        f"Purchase price: {format_inr(prop.purchase_price)}\n"
        f"Area: {prop.area_sqft} sq ft\n"
        f"{date_label}: {prop.purchase_date.isoformat()}\n"
        f"Expected monthly rent: {format_inr(prop.monthly_rent)}"
    )

    pdf.heading("Recurring expenses (user-entered)")
    if not prop.expenses:
        pdf.line_text("No expenses entered.")
    for e in prop.expenses:
        status = ""
        if e in r.excluded_expenses:
            status = "  [optional - excluded]"
        elif e.is_optional:
            status = "  [optional - included]"
        pdf.line_text(
            f"- {e.name}: {format_inr(e.amount)} {e.frequency} "
            f"= {format_inr(e.annual_amount)} per year{status}"
        )

    pdf.heading("Results (annual)")
    pdf.line_text(
        f"GROSS - annual income: {format_inr(r.annual_gross_income)} | "
        f"yield: {format_percent(r.annual_gross_yield)}",
        bold=True,
    )
    pdf.line_text(
        f"NET - annual expenses: {format_inr(r.annual_expenses)} | "
        f"annual income: {format_inr(r.annual_net_income)} | "
        f"yield: {format_percent(r.annual_net_yield)}",
        bold=True,
    )

    pdf.heading("Formulas")
    for line in describe_formulas(r).values():
        pdf.line_text(line, size=9)
    pdf.line_text(f"Calculation period: {CALC_PERIOD}", size=9)

    pdf.heading("Assumptions and limitations")
    pdf.line_text(DISCLAIMER, size=9)
    for item in LIMITATIONS:
        pdf.line_text(f"- {item}", size=9)

    return bytes(pdf.output())