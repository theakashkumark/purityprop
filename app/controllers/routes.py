import re

from flask import Blueprint, Response, session, render_template, redirect, url_for, request

from ..models.calculations import  calculate
from ..views.contents import CALC_PERIOD, DISCLAIMER, LIMITATIONS
from ..views.formatters import describe_formulas
from ..views.pdf import build_pdf
from .intake import build_property_input
from .validators import PROPERTY_TYPES, ValidationError
from ..views.charts import build_charts

bp = Blueprint("main",__name__)

DEMO = {
    "property_type": "Apartment",
    "locality": "Demo locality (sample data)",
    "purchase_price": "5000000",
    "area_sqft": "1000",
    "purchase_date": "2027-01-15",
    "date_is_planned": True,
    "monthly_rent": "25000",
    "is_demo": True,
    "expenses": [
        {"name": "Maintenance", "amount": "30000", "frequency": "yearly",
         "is_optional": False, "included": True},
        {"name": "Property tax", "amount": "12000", "frequency": "yearly",
         "is_optional": False, "included": True},
        {"name": "Insurance", "amount": "6000", "frequency": "yearly",
         "is_optional": False, "included": True},
        {"name": "Management charges", "amount": "12000", "frequency": "yearly",
         "is_optional": True, "included": True},
    ],
}

def parse_form(form) -> dict:
    indices = sorted({int(m.group(1)) for key in form if (m := re.match(r"exp-(\d+)-", key))})
    expenses = []
    for i in indices:
        name = form.get(f"exp-{i}-name","").strip()
        amount = form.get(f"exp-{i}-amount","").strip()
        if not name and not amount:
            continue
        optional = f"exp-{i}-optional" in form
        expenses.append({
            "name": name,
            "amount": amount,
            "frequence": form.get("exp-{i}-frequency","yearly"),
            "optional": optional,
            "included": f"exp-{i}-included" in form if optional else True
        }) 
    return {
        "property_type": form.get("property_type",""),
        "locality": form.get("locality",""),
        "purchase_price": form.get("purchase_price",""),
        "area_sqft": form.get("area_sqft",""),
        "purchase_date": form.get("purchase_date",""),
        "date_is_planned": "date_is_planned" in form,
        "monthly_rent": form.get("monthly_rent",""),
        "is_demo": "is_demo" in form,
        "expenses": expenses
    }

def load_analysis():
    raw = session.get("raw")
    if not raw:
        return None
    prop = build_property_input(raw)
    return raw, prop, calculate(prop)

@bp.route("/", methods = ["GET", "POST"])
def index():
    if request.method == "POST":
        raw = parse_form(request.form)
        try:
            build_property_input(raw)
        except ValidationError as e:
            return render_template("form.html", values=raw, errors=e.errors, property_types=PROPERTY_TYPES)

        session["raw"] = raw
        return redirect(url_for("main.results"))

    values = DEMO if request.args.get("demo")  else {"expenses": []}
    return render_template("form.html", values=values, errors={}, property_types=sorted(PROPERTY_TYPES)) 

@bp.route("/results")
def results():
    loaded = load_analysis()

    if not loaded:
        return redirect(url_for("main.index"))
    raw, prop, results = loaded

    return render_template(
        "results.html",  raw=raw, prop=prop, r=results,
        formulas=describe_formulas(results),
        charts=build_charts(results),
        calc_period=CALC_PERIOD, disclaimer=DISCLAIMER, limitations = LIMITATIONS
    )

@bp.route("/report.pdf")
def report_pdf():
    loaded = load_analysis()
    if loaded is None:
        return redirect(url_for("main.index"))
    raw, prop, results = loaded
    pdf_bytes = build_pdf(prop, results, is_demo= raw.get("is_demo", False))
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": "attachment; filename=investment_summary.pdf"}
    )