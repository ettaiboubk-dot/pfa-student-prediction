mock_provider "aws" {
  mock_data "aws_availability_zones" {
    defaults = { names = ["us-east-1a"] }
  }
  mock_data "aws_ami" {
    defaults = { id = "ami-0123456789abcdef0" }
  }
}
run "academy" {
  command = plan
  assert {
    condition     = length(aws_instance.node) == 3 && alltrue([for n in aws_instance.node : n.instance_type == "t3.small" && n.iam_instance_profile == "LabInstanceProfile" && n.metadata_options[0].http_tokens == "required"])
    error_message = "Gabarit Academy incorrect."
  }
  assert {
    condition     = length(aws_vpc_security_group_ingress_rule.internal) == 3 && alltrue([for r in aws_vpc_security_group_ingress_rule.internal : r.cidr_ipv4 == null && r.cidr_ipv6 == null && contains([6443, 8472, 10250], r.from_port)])
    error_message = "Entrée réseau inattendue."
  }
  assert {
    condition     = aws_ebs_volume.mysql.encrypted && aws_ebs_volume.mysql.size <= 35 && aws_ebs_volume.mysql.availability_zone == aws_subnet.nodes.availability_zone
    error_message = "Volume MySQL incompatible."
  }
  assert {
    condition     = length(aws_ecr_repository.app) == 2 && alltrue([for r in aws_ecr_repository.app : !r.force_delete && r.image_tag_mutability == "IMMUTABLE"])
    error_message = "Registres non conformes."
  }
}
run "region_refusee" {
  command = plan
  variables {
    region = "eu-west-3"
  }
  expect_failures = [var.region]
}
