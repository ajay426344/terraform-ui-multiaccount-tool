from __future__ import annotations
import json
from flask import Blueprint, render_template
from app.settings import Settings

bp = Blueprint("status", __name__)

@bp.get("/status")
def view_status():
    def load(p):
        try:
            return json.load(open(p,"r"))
        except Exception:
            return {}
    return render_template("status.html",
        apply_status=load(Settings.APPLY_STATUS),
        destroy_status=load(Settings.DESTROY_STATUS),
        outputs=load(Settings.OUTPUTS_JSON),
        app_name=Settings.APP_NAME,
    )
