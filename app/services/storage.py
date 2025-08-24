from __future__ import annotations
import json, os
from typing import Dict, Any
from app.settings import Settings

def load_instances_map() -> Dict[str, Any]:
    try:
        with open(Settings.INSTANCES_JSON, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_instances_map(obj: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(Settings.INSTANCES_JSON), exist_ok=True)
    with open(Settings.INSTANCES_JSON, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)

def reset_generated_files() -> None:
    for p in (Settings.GENERATED_TF, Settings.OUTPUTS_JSON):
        try:
            os.remove(p)
        except FileNotFoundError:
            pass
