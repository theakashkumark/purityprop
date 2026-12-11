import sqlite3
from datetime import datetime, date, timezone
from decimal import Decimal
from pathlib import Path

from .entities import YieldResult, Expense,  PropertyInput

SCHEMA = """
CREATE TABLE IF NOT EXISTS analyses (
    id                  INTEGER PRIMARY KEY,
    created_at          TEXT NOT NULL,
    updated_at          TEXT NOT NULL,
    title               TEXT,
    property_type       TEXT NOT NULL,
    locality            TEXT NOT NULL,
    purchase_price      TEXT NOT NULL,
    area_sqft           TEXT NOT NULL,
    purchase_date       TEXT NOT NULL,
    date_is_planned     INTEGER NOT NULL,
    monthly_rent        TEXT NOT NULL,
    annual_gross_income TEXT NOT NULL,
    annual_expenses     TEXT NOT NULL,
    annual_net_income   TEXT NOT NULL,
    annual_gross_yield  TEXT NOT NULL,
    annual_net_yield    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS expenses (
    id          INTEGER PRIMARY KEY,
    analysis_id INTEGER NOT NULL REFERENCES analyses(id) ON DELETE CASCADE,
    position    INTEGER NOT NULL,
    name        TEXT NOT NULL,
    amount      TEXT NOT NULL,
    frequency   TEXT NOT NULL CHECK (frequency IN ('monthly', 'yearly')),
    is_optional INTEGER NOT NULL,
    included    INTEGER NOT NULL
);


CREATE INDEX IF NOT EXISTS idx_expenses_analysis ON expenses(analysis_id);
"""

def connect(path) -> sqlite3.Connection:
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)

def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _analysis_values(prop: PropertyInput, r: YieldResult) -> tuple:
    return (
        prop.property_type,
        prop.locality,
        str(prop.purchase_price),
        str(prop.area_sqft),
        prop.purchase_date.isoformat(),
        int(prop.date_is_planned),
        str(prop.monthly_rent),
        str(r.annual_gross_income),
        str(r.annual_expenses),
        str(r.annual_net_income),
        str(r.annual_gross_yield),
        str(r.annual_net_yield)
    )

def _insert_expenses(conn, analysis_id: int, expenses) -> None:
    conn.executemany(
        """INSERT INTO expenses
        (analysis_id, position, name, amount, frequency, is_optional, included)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (analysis_id, i, e.name, str(e.amount), e.frequency, int(e.is_optional), int(e.included),)
            for i,e in enumerate(expenses)
        ]
    )

def save_analysis(conn, prop: PropertyInput, result: YieldResult, *, title: str | None = None) -> int:
    now = _now()
    with conn:
        cur = conn.execute(
            """INSERT INTO analyses
            (created_at, updated_at, title, property_type, locality, purchase_price,
                area_sqft, purchase_date, date_is_planned, monthly_rent, 
                annual_gross_income, annual_expenses, annual_net_income,
                annual_gross_yield, annual_net_yield)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
               (now, now, title, *_analysis_values(prop, result),)
        )
        analysis_id = cur.lastrowid
        _insert_expenses(conn, analysis_id, prop.expenses)
    return analysis_id

def update_analysis(conn, analysis_id: int, prop: PropertyInput, result: YieldResult, *, title: str | None = None)-> bool:
    with conn:
        cur = conn.execute(
            """UPDATE analyses SET
                   updated_at = ?, title = ?, property_type = ?, locality = ?,
                   purchase_price = ?, area_sqft = ?, purchase_date = ?,
                   date_is_planned = ?, monthly_rent = ?,
                   annual_gross_income = ?, annual_expenses = ?, annual_net_income = ?,
                   annual_gross_yield = ?, annual_net_yield = ?
               WHERE id = ?""",
            (_now(), title, *_analysis_values(prop, result), analysis_id,)
        )
        if cur.rowcount==0:
            return False

        conn.execute("DELETE FROM expenses WHERE analysis_id = ?", (analysis_id,))
        _insert_expenses(conn, analysis_id, prop.expenses)
    return True

def get_analysis(conn, analysis_id: int):
    row = conn.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
    if row is None:
        return None

    expense_row = conn.execute("SELECT * FROM expenses WHERE analysis_id = ? ORDER BY position", (analysis_id,)).fetchall()
    expenses = tuple(
        Expense(
            name = e["name"],
            amount=Decimal(e["amount"]),
            frequency=e["frequency"],
            is_optional=bool(e["is_optional"]),
            included=bool(e["included"])
        )
        for e in expense_row
    )

    prop = PropertyInput(
        property_type=row["property_type"],
        locality=row["locality"],
        purchase_price=Decimal(row["purchase_price"]),
        area_sqft=Decimal(row["area_sqft"]),
        purchase_date=date.fromisoformat(row["purchase_date"]),
        date_is_planned=bool(row["date_is_planned"]),
        monthly_rent=Decimal(row["monthly_rent"]),
        expenses=expenses,
    )
    meta = {
        "id": row["id"],
        "title": row["title"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }
    return prop, meta

def list_analysis(conn) -> list[dict]:
    rows = conn.execute(
        """SELECT id, created_at, updated_at, title, property_type, locality,
                  purchase_price, monthly_rent,
                  annual_gross_yield, annual_net_yield
           FROM analyses ORDER BY id DESC"""
    ).fetchall()
    result = []
    for r in rows:
        item = dict(r)
        for key in ("purchase_price", "monthly_rent", "annual_gross_yield", "annual_net_yield"):
            item[key] = Decimal(item[key])
        result.append(item)
    return result

def delete_analysis(conn, analysis_id: int) -> bool:
    with conn:
        cur = conn.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
    return cur.rowcount > 0
