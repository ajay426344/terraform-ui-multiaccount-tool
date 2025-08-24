from __future__ import annotations
from flask import Blueprint, current_app, Response
from app.settings import Settings

bp = Blueprint("logs", __name__)

def _tail(path: str, n: int = 5000) -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = f.read()
        return data[-n:]
    except Exception as e:
        return f"(no logs yet) {e}"

@bp.get("/apply_logs")
def apply_logs():
    return Response(_tail(Settings.APPLY_LOG), mimetype="text/plain")

@bp.get("/destroy_logs")
def destroy_logs():
    return Response(_tail(Settings.DESTROY_LOG), mimetype="text/plain")
