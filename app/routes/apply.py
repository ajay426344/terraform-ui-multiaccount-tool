from __future__ import annotations
from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from threading import Thread
from app.services.aws import list_org_accounts, list_regions, list_vpcs, list_subnets, list_keypairs
from app.services.storage import load_instances_map, save_instances_map, reset_generated_files
from app.services.terraform import sync_generated_tf, run_terraform
from app.settings import Settings

bp = Blueprint("apply", __name__)

@bp.get("/apply")
def apply_form():
    return render_template("apply.html", app_name=Settings.APP_NAME)

@bp.get("/api/accounts")
def api_accounts():
    return jsonify({"accounts": list_org_accounts()})

@bp.get("/api/regions")
def api_regions():
    account_id = request.args.get("account_id","")
    return jsonify({"regions": list_regions(account_id)})

@bp.get("/api/vpcs")
def api_vpcs():
    aid = request.args.get("account_id",""); region = request.args.get("region","")
    return jsonify({"vpcs": list_vpcs(aid, region)})

@bp.get("/api/subnets")
def api_subnets():
    aid = request.args.get("account_id",""); region = request.args.get("region",""); vpc = request.args.get("vpc_id","")
    return jsonify({"subnets": list_subnets(aid, region, vpc)})

@bp.get("/api/keypairs")
def api_keypairs():
    aid = request.args.get("account_id",""); region = request.args.get("region","")
    return jsonify({"keypairs": list_keypairs(aid, region)})

@bp.post("/apply")
def apply_submit():
    form = request.form
    key = f'{form["account_id"]}:{form["region"]}:{form["private_ip"]}'
    instances = load_instances_map()
    instances[key] = {
        "account_id": form["account_id"],
        "region": form["region"],
        "os_type": form.get("os_type","linux"),
        "instance_type": form.get("instance_type","t3.micro"),
        "vpc_id": form["vpc_id"],
        "subnet_id": form["subnet_id"],
        "private_ip": form["private_ip"],
        "key_name": form.get("key_name",""),
        "instance_name": form.get("instance_name",""),
        "tags": {},
    }
    save_instances_map(instances)
    reset_generated_files()
    sync_generated_tf(instances)

    # run terraform in background
    Thread(target=run_terraform, args=("apply", Settings.APPLY_LOG, Settings.APPLY_STATUS), daemon=True).start()
    return redirect(url_for("status.view_status"))
