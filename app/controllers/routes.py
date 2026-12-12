import re

from flask import Blueprint, Response, abort, current_app, g, render_template, redirect, url_for, request

from ..models.calculations import  calculate
from ..models.database import (
    connect, get_analysis, list_analysis, save_analysis, update_analysis, delete_analysis
)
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
         "is_optional": False, "included": True},
    ],
}

def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db

def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def parse_edit_id(text):
    text = (text or "").strip()
    return int(text) if text.isdigit() else None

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
            "frequency": form.get(f"exp-{i}-frequency","yearly"),
            "is_optional": optional,
            "included": f"exp-{i}-included" in form if optional else True
        }) 
    return {
        "edit_id": parse_edit_id(form.get("edit_id")),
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

def to_form_values(prop, meta) -> dict:
    return {
        "edit_id": meta["id"],
        "property_type": prop.property_type,
        "locality": prop.locality,
        "purchase_price": str(prop.purchase_price),
        "area_sqft": str(prop.area_sqft),
        "purchase_date": prop.purchase_date.isoformat(),
        "date_is_planned": prop.date_is_planned,
        "monthly_rent": str(prop.monthly_rent),
        "expenses": [
            {"name": e.name, "amount": str(e.amount), "frequency": e.frequency,
             "is_optional": e.is_optional, "included": e.included}
            for e in prop.expenses
        ],
    }

def render_form(values, errors=None, demo=False):
    return render_template(
        "form.html", values=values, errors=errors or {},
        property_types=sorted(PROPERTY_TYPES), demo=demo
    )

def load_or_404(analysis_id):
    found = get_analysis(get_db(), analysis_id)
    if not found:
        abort(404)
    return found

@bp.route("/", methods = ["GET", "POST"])
def index():
    if request.method == "POST":
        raw = parse_form(request.form)
        try:
            prop = build_property_input(raw)
        except ValidationError as e:
            return render_form(raw, e.errors)

        result = calculate(prop)
        db = get_db()

        if raw["edit_id"] is not None:
            if not update_analysis(db, raw["edit_id"], prop, result):
                abort(404)
            analysis_id = raw["edit_id"]
        else:
            analysis_id = save_analysis(db, prop, result) 
        return redirect(url_for("main.view", analysis_id=analysis_id))

    values = DEMO if request.args.get("demo")  else {"expenses": []}
    return render_form(values) 

@bp.route("/records")
def records():
    return render_template("records.html", analyses=list_analysis(get_db()))


@bp.route("/analysis/<int:analysis_id>")
def view(analysis_id):
    prop, meta = load_or_404(analysis_id)
    results = calculate(prop)
    return render_template(
        "results.html",  meta=meta, prop=prop, r=results,
        formulas=describe_formulas(results),
        charts=build_charts(results),
        calc_period=CALC_PERIOD, disclaimer=DISCLAIMER, limitations = LIMITATIONS
    )

@bp.route("/analysis/<int:analysis_id>/edit")
def edit(analysis_id):
    prop, meta = load_or_404(analysis_id)
    return render_form(to_form_values(prop, meta))

@bp.route("/analysis/<int:analysis_id>/report.pdf")
def report_pdf(analysis_id):
    prop, _ = load_or_404(analysis_id)
    pdf_bytes = build_pdf(prop, calculate(prop))
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=investment_summary_{analysis_id}.pdf"}
    )

@bp.route("/analysis/<int:analysis_id>/delete", methods=["POST"])
def delete(analysis_id):
    if not delete_analysis(get_db(), analysis_id):
        abort(404)
    return redirect(url_for("main.records"))