# terraform/modules/ec2_stack/main.tf

# The module expects an aliased provider to be passed by the root (generated.tf):
# module "whatever" {
#   providers = { aws = aws.a123... }
#   ...
# }

# Data sources for AMIs by os_type
data "aws_ami" "al2" {
  owners      = ["amazon"]
  most_recent = true
  filter {
    name   = "name"
    values = ["amzn2-ami-hvm-*-x86_64-gp2"]
  }
}

data "aws_ami" "windows2019" {
  owners      = ["801119661308"] # Amazon Windows
  most_recent = true
  filter {
    name   = "name"
    values = ["Windows_Server-2019-English-Full-Base-*"]
  }
}

data "aws_ami" "windows2022" {
  owners      = ["801119661308"] # Amazon Windows
  most_recent = true
  filter {
    name   = "name"
    values = ["Windows_Server-2022-English-Full-Base-*"]
  }
}

locals {
  # Safe ternary chaining with parentheses
  selected_ami = var.os_type == "windows2019" ? data.aws_ami.windows2019.id : (
    var.os_type == "windows2022" ? data.aws_ami.windows2022.id : data.aws_ami.al2.id
  )
}

resource "aws_instance" "this" {
  ami                    = local.selected_ami
  instance_type          = var.instance_type
  subnet_id              = var.subnet_id
  private_ip             = var.private_ip
  associate_public_ip_address = false

  # Optional key
  key_name = length(var.key_name) > 0 ? var.key_name : null

  tags = merge(
    {
      "Name"   = length(var.instance_name) > 0 ? var.instance_name : "tfui-ec2"
      "Region" = var.region
    },
    var.tags
  )
}

