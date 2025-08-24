from __future__ import annotations
import boto3
from botocore.config import Config
from typing import List, Dict
from app.settings import Settings

def _session_for(account_id: str | None, region: str | None):
    if account_id:
        return boto3.session.Session(region_name=region or Settings.DEFAULT_REGION)
    return boto3.session.Session(region_name=region or Settings.DEFAULT_REGION)

def organizations_client():
    return boto3.client("organizations", config=Config(retries={"max_attempts": 6, "mode": "standard"}))

def list_org_accounts() -> List[Dict[str, str]]:
    # If TFUI_ACCOUNTS provided, honor that
    raw = Settings.ACCOUNTS_RAW.strip()
    if raw:
        out = []
        for item in raw.split(","):
            piece = item.strip()
            if not piece:
                continue
            if ":" in piece:
                aid, name = piece.split(":", 1)
            else:
                aid, name = piece, piece
            out.append({"account_id": aid.strip(), "name": name.strip(), "source": "env"})
        return out

    # Else try AWS Organizations
    try:
        org = organizations_client()
        paginator = org.get_paginator("list_accounts")
        items = []
        for page in paginator.paginate():
            for a in page.get("Accounts", []):
                items.append({"account_id": a["Id"], "name": a["Name"], "source": "org"})
        # Always include current account as a fallback
        sts = boto3.client("sts")
        cur = sts.get_caller_identity()["Account"]
        items.append({"account_id": cur, "name": f"{cur} (current)", "source": "current"})
        # de-dup
        seen = set(); uniq = []
        for a in items:
            if a["account_id"] in seen: continue
            seen.add(a["account_id"]); uniq.append(a)
        return uniq
    except Exception:
        sts = boto3.client("sts")
        cur = sts.get_caller_identity()["Account"]
        return [{"account_id": cur, "name": f"{cur} (current)", "source": "current"}]

def assume_role_for(account_id: str, region: str):
    # Return a boto3 session/client for target account via STS AssumeRole
    role_arn = f"arn:aws:iam::{account_id}:role/{Settings.ASSUME_ROLE_NAME}"
    params = {"RoleArn": role_arn, "RoleSessionName": "TFUI-Session"}
    if Settings.EXTERNAL_ID:
        params["ExternalId"] = Settings.EXTERNAL_ID
    sts = boto3.client("sts", region_name=region or Settings.DEFAULT_REGION)
    creds = sts.assume_role(**params)["Credentials"]
    session = boto3.session.Session(
        aws_access_key_id=creds["AccessKeyId"],
        aws_secret_access_key=creds["SecretAccessKey"],
        aws_session_token=creds["SessionToken"],
        region_name=region or Settings.DEFAULT_REGION,
    )
    return session

def list_regions(account_id: str) -> List[str]:
    sess = assume_role_for(account_id, Settings.DEFAULT_REGION) if account_id else boto3.session.Session()
    ec2 = sess.client("ec2")
    resp = ec2.describe_regions(AllRegions=False)
    return [r["RegionName"] for r in resp.get("Regions", [])]

def list_vpcs(account_id: str, region: str):
    sess = assume_role_for(account_id, region) if account_id else boto3.session.Session(region_name=region)
    ec2 = sess.client("ec2", region_name=region)
    vpcs = ec2.describe_vpcs().get("Vpcs", [])
    return [{"vpc_id": v["VpcId"], "cidr": v["CidrBlock"]} for v in vpcs]

def list_subnets(account_id: str, region: str, vpc_id: str):
    sess = assume_role_for(account_id, region) if account_id else boto3.session.Session(region_name=region)
    ec2 = sess.client("ec2", region_name=region)
    subs = ec2.describe_subnets(Filters=[{"Name":"vpc-id","Values":[vpc_id]}]).get("Subnets", [])
    out = []
    for s in subs:
        out.append({"subnet_id": s["SubnetId"], "cidr": s["CidrBlock"], "az": s.get("AvailabilityZone","")})
    return out

def list_keypairs(account_id: str, region: str):
    sess = assume_role_for(account_id, region) if account_id else boto3.session.Session(region_name=region)
    ec2 = sess.client("ec2", region_name=region)
    r = ec2.describe_key_pairs()
    return [k["KeyName"] for k in r.get("KeyPairs", [])]
