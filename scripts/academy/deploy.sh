#!/usr/bin/env bash
set -euo pipefail
root=$(pwd)
: "${TF_DIR:=$HOME/pfa22/terraform}"
cd "$TF_DIR"
export AWS_PAGER=""
test "$(aws sts get-caller-identity --query Account --output text)" = "$(cat .academy-account)"
srv=$(terraform output -json nodes | jq -er .server.id)
registry=$(terraform output -json registries | jq -er '.api|split("/")[0]')
cd "$root"
[[ $1 =~ ^[0-9a-f]{7,40}$ ]]
pkg=$(tar -czf - -C k8s init.yaml application.yaml -C ../scripts/academy release.sh | base64 -w0)
cmd="set -eu; mkdir -p /root/pfa-release; cd /root/pfa-release; echo $pkg | base64 -d | tar xzf -; bash release.sh $registry $1"
id=$(aws ssm send-command --instance-ids "$srv" --document-name AWS-RunShellScript --parameters "$(jq -nc --arg cmd "$cmd" '{commands:[$cmd]}')" --query Command.CommandId --output text)
for i in {1..210}; do
 sleep 5
 state=$(aws ssm get-command-invocation --instance-id "$srv" --command-id "$id" --query Status --output text)
 case "$state" in
 Success) aws ssm get-command-invocation --instance-id "$srv" --command-id "$id" --query StandardOutputContent --output text; exit 0;;
 Pending|InProgress|Delayed) continue;;
 *) echo "SSM $state. Inspect the deployment in Systems Manager." >&2; exit 1;;
 esac
done
exit 1
