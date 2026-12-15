data "aws_ami" "linux" {
  most_recent = true
  owners      = ["amazon"]
  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-kernel-6.1-x86_64"]
  }
}
resource "aws_instance" "node" {
  for_each                    = local.nodes
  ami                         = data.aws_ami.linux.id
  instance_type               = "t3.small"
  subnet_id                   = aws_subnet.nodes.id
  associate_public_ip_address = true
  vpc_security_group_ids      = [aws_security_group.cluster.id]
  iam_instance_profile        = "LabInstanceProfile"
  metadata_options {
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }
  credit_specification {
    cpu_credits = "standard"
  }
  root_block_device {
    volume_type = "gp3"
    volume_size = 20
    encrypted   = true
  }
  tags       = { Name = "predictedu-${each.key}" }
  depends_on = [aws_route_table_association.nodes, aws_vpc_security_group_egress_rule.https]
}
resource "aws_ebs_volume" "mysql" {
  availability_zone = local.zone
  size              = 10
  type              = "gp3"
  encrypted         = true
  tags              = { Name = "predictedu-mysql" }
}
resource "aws_volume_attachment" "mysql" {
  device_name = "/dev/sdf"
  volume_id   = aws_ebs_volume.mysql.id
  instance_id = aws_instance.node["db"].id
}
resource "aws_ecr_repository" "app" {
  for_each             = toset(["api", "web"])
  name                 = "predictedu/${each.key}"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = false
  image_scanning_configuration {
    scan_on_push = true
  }
}
output "nodes" {
  value = { for k, v in aws_instance.node : k => { id = v.id, ip = v.private_ip } }
}
output "registries" {
  value = { for k, v in aws_ecr_repository.app : k => v.repository_url }
}
output "mysql_volume" {
  value = aws_ebs_volume.mysql.id
}
