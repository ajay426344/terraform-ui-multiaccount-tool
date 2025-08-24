from __future__ import annotations
import os, json, pathlib

def _bool(val: str, default=False):
    if val is None:
        return default
    return str(val).lower() in ("1","true","t","yes","y","on")

class Settings:
    # App
    APP_NAME = os.getenv("TFUI_APP_NAME", "Terraform UI")
    DEBUG = _bool(os.getenv("TFUI_DEBUG","false"))
    SECRET_KEY = os.getenv("TFUI_SECRET_KEY", "use-a-long-random-secret")

    # Terraform
    TF_DIR = os.getenv("TFUI_TF_DIR", "/app/terraform")
    TF_BIN = os.getenv("TFUI_TF_BIN", "terraform")
    GENERATED_TF = os.path.join(TF_DIR, "generated.tf")
    APPLY_LOG = os.path.join(TF_DIR, "terraform_apply.log")
    DESTROY_LOG = os.path.join(TF_DIR, "terraform_destroy.log")
    APPLY_STATUS = os.path.join(TF_DIR, "apply_status.json")
    DESTROY_STATUS = os.path.join(TF_DIR, "destroy_status.json")
    OUTPUTS_JSON = os.path.join(TF_DIR, "outputs.json")
    INSTANCES_JSON = os.path.join(TF_DIR, "instances.json")

    # AWS cross-account
    ACCOUNTS_RAW = os.getenv("TFUI_ACCOUNTS", "")  # optional csv "id[:name]"
    ASSUME_ROLE_NAME = os.getenv("TFUI_ASSUME_ROLE_NAME", "OrganizationAccountAccessRole")
    EXTERNAL_ID = os.getenv("TFUI_EXTERNAL_ID", "")

    DEFAULT_REGION = os.getenv("AWS_REGION", "us-east-1")
