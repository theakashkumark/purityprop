import os
from flask import Flask

from .views.formatters import format_currency, format_percent
from .controllers.routes import bp

def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder = "views/templates",
        static_folder = "views/static",
    )
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev")

    app.jinja_env.filters["inr"] = format_currency
    app.jinja_env.filters["pct"] = format_percent

    app.register_blueprint(bp)

    return app
