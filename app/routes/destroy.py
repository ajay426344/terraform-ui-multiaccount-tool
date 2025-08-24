from __future__ import annotations
import json
from threading import Thread
from flask import Blueprint, request, render_template, redirect, url_for
from app.services.storage import load_instances_map, save_instances_map
from app.services.terraform import sync_generated_tf, run_terraform
from app.settings import Settings

bp = Blueprint("destroy", __name__)

@bp.get("/destroy")
def destroy_form():
    instances = load_instances_map()
    return render_template("destroy.html", instances=instances, app_name=Settings.APP_NAME)

@bp.post("/destroy")
def destroy_submit():
    password = request.form.get("password","")
    if password != Settings.DESTROY_PASSWORD:
        return "Invalid password", 403
    # remove selected instances
    selected = request.form.getlist("instance_keys")
    instances = load_instances_map()
    for k in selected:
        instances.pop(k, None)
    save_instances_map(instances)
    sync_generated_tf(instances)
    Thread(target=run_terraform, args=("apply", Settings.DESTROY_LOG, Settings.DESTROY_STATUS), daemon=True).start()
    return redirect(url_for("status.view_status"))
