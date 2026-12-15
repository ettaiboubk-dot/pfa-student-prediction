variable "region" {
  type    = string
  default = "us-east-1"
  validation {
    condition     = contains(["us-east-1", "us-west-2"], var.region)
    error_message = "Région interdite dans le Sandbox."
  }
}

data "aws_availability_zones" "active" {
  state = "available"
}
locals {
  zone  = sort(data.aws_availability_zones.active.names)[0]
  nodes = toset(["server", "app", "db"])
  ports = {
    api     = { port = 6443, protocol = "tcp" }
    kubelet = { port = 10250, protocol = "tcp" }
    flannel = { port = 8472, protocol = "udp" }
  }
}
resource "aws_vpc" "lab" {
  cidr_block           = "10.80.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true
}
resource "aws_subnet" "nodes" {
  vpc_id            = aws_vpc.lab.id
  availability_zone = local.zone
  cidr_block        = cidrsubnet(aws_vpc.lab.cidr_block, 8, 1)
}
resource "aws_subnet" "isolated" {
  vpc_id            = aws_vpc.lab.id
  availability_zone = local.zone
  cidr_block        = cidrsubnet(aws_vpc.lab.cidr_block, 8, 2)
}
resource "aws_internet_gateway" "lab" {
  vpc_id = aws_vpc.lab.id
}
resource "aws_route_table" "nodes" {
  vpc_id = aws_vpc.lab.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.lab.id
  }
}
resource "aws_route_table_association" "nodes" {
  subnet_id      = aws_subnet.nodes.id
  route_table_id = aws_route_table.nodes.id
}
resource "aws_security_group" "cluster" {
  name_prefix = "predictedu-"
  vpc_id      = aws_vpc.lab.id
  description = "K3s members only - administration via SSM"
}
resource "aws_vpc_security_group_ingress_rule" "internal" {
  for_each                     = local.ports
  security_group_id            = aws_security_group.cluster.id
  referenced_security_group_id = aws_security_group.cluster.id
  ip_protocol                  = each.value.protocol
  from_port                    = each.value.port
  to_port                      = each.value.port
}
resource "aws_vpc_security_group_egress_rule" "internal" {
  security_group_id            = aws_security_group.cluster.id
  referenced_security_group_id = aws_security_group.cluster.id
  ip_protocol                  = "-1"
}
resource "aws_vpc_security_group_egress_rule" "https" {
  security_group_id = aws_security_group.cluster.id
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  cidr_ipv4         = "0.0.0.0/0"
}
