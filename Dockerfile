# Production image with Terraform + Python + Gunicorn
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl unzip bash git && \
    rm -rf /var/lib/apt/lists/*

# ---- Terraform (pin, but overridable at build time) ----
ARG TF_VERSION=1.8.5
RUN curl -fsSL https://releases.hashicorp.com/terraform/${TF_VERSION}/terraform_${TF_VERSION}_linux_amd64.zip -o /tmp/terraform.zip && \
    unzip /tmp/terraform.zip -d /usr/local/bin && \
    rm /tmp/terraform.zip && \
    terraform -version

WORKDIR /app

# ---- Python deps ----
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---- App code ----
COPY app /app/app
COPY terraform /app/terraform

# ---- Non-root, writable state dir ----
RUN useradd -m appuser && \
    chown -R appuser:appuser /app
USER appuser

# ---- App defaults (all can be overridden by real env at run time) ----
# IMPORTANT: Use the *provision* role + ExternalId by default for cross-account
ENV TFUI_APP_NAME="Terraform UI" \
    TFUI_DEBUG="false" \
    TFUI_SECRET_KEY="changeme-in-prod" \
    TFUI_TF_DIR="/app/terraform" \
    TFUI_TF_BIN="terraform" \
    TFUI_ACCOUNTS="" \
    TFUI_ASSUME_ROLE_NAME="TerraformProvisionRole" \
    TFUI_EXTERNAL_ID="TFUI-Prod-ExternalID-426344" \
    TFUI_ASSUME_IN_SAME_ACCOUNT="false" \
    DESTROY_PASSWORD="Destroy@123" \
    AWS_REGION="us-east-1" \
    # Let boto3 pick up ~/.aws/config (SSO or shared config) if you mount it
    AWS_SDK_LOAD_CONFIG=1

EXPOSE 8080

# ---- Gunicorn entrypoint ----
CMD ["gunicorn", "-c", "app/gunicorn.conf.py", "app.run:create_app()"]

