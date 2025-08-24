# terraform/main.tf
terraform {
  required_version = ">= 1.3.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 6.10.0"
    }
  }
}

# Keep the root provider *unaliased* for any local data/tools, if needed.
# All cross-account/region providers are emitted in generated.tf with aliases
# and then passed to child modules via "providers = { aws = aws.alias }".
provider "aws" {
  region = var.default_region
}

variable "default_region" {
  type        = string
  description = "Baseline region for root-level operations"
  default     = "us-east-1"
}

