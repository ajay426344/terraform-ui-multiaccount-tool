from __future__ import annotations
from flask import Blueprint, jsonify
from app.services.storage import load_instances_map

bp = Blueprint("inventory", __name__)

@bp.get("/api/inventory")
def api_inventory():
    return jsonify(load_instances_map())
