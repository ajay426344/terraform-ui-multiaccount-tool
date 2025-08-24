from __future__ import annotations
import os
from flask import Flask, redirect, url_for
from werkzeug.middleware.proxy_fix import ProxyFix
from .settings import Settings

def create_app() -> Flask:
    pkg_dir = os.path.dirname(os.path.abspath(__file__))
    template_folder = os.path.join(pkg_dir, "ui")
    static_folder = os.path.join(pkg_dir, "static")

    app = Flask(__name__, template_folder=template_folder, static_folder=static_folder, static_url_path="/static")
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)  # type: ignore

    app.config.update(SECRET_KEY=Settings.SECRET_KEY, JSON_SORT_KEYS=False, APP_NAME=Settings.APP_NAME)

    # Blueprints
    from .routes.apply import bp as apply_bp
    from .routes.status import bp as status_bp
    from .routes.logs import bp as logs_bp
    from .routes.destroy import bp as destroy_bp
    from .routes.inventory import bp as inv_bp

    app.register_blueprint(apply_bp)
    app.register_blueprint(status_bp)
    app.register_blueprint(logs_bp)
    app.register_blueprint(destroy_bp)
    app.register_blueprint(inv_bp)

    @app.get("/")
    def _root():
        return redirect(url_for("apply.apply_form"))

    @app.get("/healthz")
    def _health():
        return {"ok": True}, 200

    return app
