# terraform/modules/ec2_stack/variables.tf
variable "region" {
  type        = string
  description = "AWS region to deploy into"
}

variable "os_type" {
  type        = string
  description = "AMI selector: al2 | windows2019 | windows2022"
  default     = "al2"
}

variable "instance_type" {
  type        = string
  description = "EC2 instance type"
}

variable "vpc_id" {
  type        = string
  description = "Target VPC ID"
}

variable "subnet_id" {
  type        = string
  description = "Target subnet ID"
}

variable "private_ip" {
  type        = string
  description = "Static private IP to assign"
}

variable "key_name" {
  type        = string
  description = "EC2 key pair name (optional)"
  default     = ""
}

variable "instance_name" {
  type        = string
  description = "Name tag for the instance (optional)"
  default     = ""
}

variable "tags" {
  type        = map(string)
  description = "Extra tags"
  default     = {}
}

