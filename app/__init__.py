import os
from pathlib import Path
from flask import Flask

from .views.formatters import format_currency, format_percent, format_timestamp
from .controllers.routes import bp, close_db
from .models.database import connect, init_db

db_path = Path(__file__).resolve().parent.parent / "data" / "purityprop.db"

def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder = "views/templates",
        static_folder = "views/static",
    )
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev")
    app.config["DATABASE"] = str(db_path)

    conn = connect(app.config["DATABASE"])
    init_db(conn)
    conn.close()

    app.jinja_env.filters["inr"] = format_currency
    app.jinja_env.filters["pct"] = format_percent
    app.jinja_env.filters["when"] = format_timestamp

    app.register_blueprint(bp)
    app.teardown_appcontext(close_db)

    return app
