#!/usr/bin/env bash
set -euo pipefail
umask 077
tag=$1
[[ "$tag" =~ ^[0-9a-f]{7,40}$ ]]
cd "${TF_DIR:-$HOME/pfa22/terraform}"
account=$(aws sts get-caller-identity --query Account --output text)
test "$account" = "$(cat .academy-account)"
registry=$(terraform output -json registries | jq -er '.api|split("/")[0]')
test "$registry" = "$account.dkr.ecr.us-east-1.amazonaws.com"
export DOCKER_CONFIG=$(mktemp -d)
trap 'docker logout "$registry" >/dev/null 2>&1 || true' EXIT
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin "$registry"
for name in api web; do
  image="$registry/predictedu/$name:$tag"
  docker tag "pfa-$name:$tag" "$image"
  docker push "$image"
done
