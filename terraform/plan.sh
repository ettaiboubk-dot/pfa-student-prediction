#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
export AWS_PAGER="" CHECKPOINT_DISABLE=1
test "${AWS_REGION:-}" = us-east-1
id=$(aws sts get-caller-identity --query Arn --output text)
[[ "$id" == arn:aws:sts::*:assumed-role/* ]] || exit 2
echo "Role: $(cut -d/ -f2 <<<"$id")"
account=$(cut -d: -f5 <<<"$id")
if [[ -e .academy-account ]]; then
  [[ $(cat .academy-account) == "$account" ]] || exit 3
else
  echo "$account" > .academy-account
fi
export TF_DATA_DIR="/tmp/predict-$UID-$account"
mkdir -p "$TF_DATA_DIR"
cd "$TF_DATA_DIR"
if [[ ! -x terraform ]]; then
  base=https://releases.hashicorp.com/terraform/1.12.2
  file=terraform_1.12.2_linux_amd64.zip
  curl -fsSL "$base/$file" -o "$file"
  curl -fsSL "$base/terraform_1.12.2_SHA256SUMS" | grep "  $file$" | sha256sum -c -
  unzip -o "$file" terraform
fi
export PATH="$TF_DATA_DIR:$PATH"
cd - >/dev/null
terraform init -input=false -lockfile=readonly -no-color >init.log
terraform validate -no-color
terraform plan -input=false -no-color -out=academy.plan >plan.log
grep '^Plan:' plan.log
terraform show -json academy.plan | python3 -c 'import sys,json
changes=[r for r in json.load(sys.stdin)["resource_changes"] if r["mode"]=="managed"]
assert all(r["change"]["actions"]==["create"] for r in changes)
for r in changes: print(r["address"])'
