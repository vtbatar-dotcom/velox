terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.0" }
  }
}

provider "aws" {
  region = var.region
}

variable "region"        { default = "us-east-1" }
variable "instance_type" { default = "c8g.4xlarge" }  # Graviton4, 16 vCPU, 32 GB
variable "key_name"      { default = "" }

data "aws_ami" "ubuntu_arm" {
  most_recent = true
  owners      = ["099720109477"]  # Canonical
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-arm64-server-*"]
  }
}

resource "aws_security_group" "velox" {
  name        = "velox-sg"
  description = "Velox app ports"

  ingress { from_port = 22,   to_port = 22,   protocol = "tcp", cidr_blocks = ["0.0.0.0/0"] }
  ingress { from_port = 3000, to_port = 3000, protocol = "tcp", cidr_blocks = ["0.0.0.0/0"] }
  ingress { from_port = 8000, to_port = 8000, protocol = "tcp", cidr_blocks = ["0.0.0.0/0"] }
  egress  { from_port = 0,    to_port = 0,    protocol = "-1",  cidr_blocks = ["0.0.0.0/0"] }
}

resource "aws_instance" "velox" {
  ami                    = data.aws_ami.ubuntu_arm.id
  instance_type          = var.instance_type
  key_name               = var.key_name
  vpc_security_group_ids = [aws_security_group.velox.id]

  root_block_device {
    volume_size = 40
    volume_type = "gp3"
  }

  user_data = <<-SHELL
    #!/bin/bash
    set -e
    apt-get update -y
    apt-get install -y docker.io git
    systemctl enable --now docker
    curl -SL "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-aarch64" \
      -o /usr/local/bin/docker-compose && chmod +x /usr/local/bin/docker-compose

    git clone https://github.com/vtbatar-dotcom/velox /opt/velox
    cd /opt/velox

    pip3 install huggingface_hub --break-system-packages 2>/dev/null || true
    ./backend/scripts/download_models.sh

    ARM_BUILD=1 docker compose up -d
  SHELL

  tags = { Name = "velox-graviton4" }
}

output "public_ip"  { value = aws_instance.velox.public_ip }
output "app_url"    { value = "http://${aws_instance.velox.public_ip}:3000" }
output "api_url"    { value = "http://${aws_instance.velox.public_ip}:8000" }
