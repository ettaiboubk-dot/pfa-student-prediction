#!/usr/bin/env bash
set -euo pipefail
cd "$HOME/pfa22/terraform"
export AWS_PAGER=""
[[ $(aws sts get-caller-identity --query Account --output text) == "$(cat .academy-account)" ]]
nodes=$(terraform output -json nodes)
srv=$(jq -er .server.id <<<"$nodes")
ip=$(jq -er .server.ip <<<"$nodes")
remote(){
 local c
 c=$(aws ssm send-command --instance-ids "$1" --document-name AWS-RunShellScript --parameters "$(jq -nc --arg s "set -eu; $2" '{commands:[$s]}')" --query Command.CommandId --output text) || return
 aws ssm wait command-executed --command-id "$c" --instance-id "$1" || {
 aws ssm get-command-invocation --command-id "$c" --instance-id "$1" --query StandardErrorContent --output text >&2
 return 1
 }
 aws ssm get-command-invocation --command-id "$c" --instance-id "$1" --query StandardOutputContent --output text
}
if [[ $1 == check ]]; then
 remote "$srv" 'k3s kubectl get nodes; k3s kubectl get pods -A'
 exit
fi
if [[ $1 == server ]]; then
 remote "$srv" 'curl -fsSL https://get.k3s.io -o /root/pfa-install.sh; INSTALL_K3S_VERSION=v1.37.3+k3s1 INSTALL_K3S_SKIP_SELINUX_RPM=true sh /root/pfa-install.sh server --node-name predictedu-server --disable traefik --disable servicelb --disable metrics-server --node-taint dedicated=control:NoSchedule'
 exit
fi
[[ $1 == join ]]
for name in app db; do
 id=$(jq -er --arg n "$name" '.[$n].id' <<<"$nodes")
 echo "Joining $name"
 pub=$(remote "$id" 'umask 077; mkdir -p /run/pfa; openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out /run/pfa/join.pem 2>/dev/null; openssl pkey -in /run/pfa/join.pem -pubout | base64 -w0')
 [[ $pub =~ ^[A-Za-z0-9+/=]+$ ]]
 enc=$(remote "$srv" "umask 077; echo '$pub' | base64 -d > /run/pfa-$name.pub; openssl pkeyutl -encrypt -pubin -inkey /run/pfa-$name.pub -pkeyopt rsa_padding_mode:oaep -in /var/lib/rancher/k3s/server/node-token | base64 -w0")
 [[ $enc =~ ^[A-Za-z0-9+/=]+$ ]]
 remote "$id" "umask 077; mkdir -p /etc/rancher/k3s; echo '$enc' | base64 -d | openssl pkeyutl -decrypt -inkey /run/pfa/join.pem -pkeyopt rsa_padding_mode:oaep -out /etc/rancher/k3s/join; curl -fsSL https://get.k3s.io -o /root/pfa-install.sh; INSTALL_K3S_VERSION=v1.37.3+k3s1 INSTALL_K3S_SKIP_SELINUX_RPM=true K3S_URL=https://$ip:6443 K3S_TOKEN_FILE=/etc/rancher/k3s/join sh /root/pfa-install.sh agent --node-name predictedu-$name --node-label workload=$name >/root/pfa-join.log 2>&1; systemctl is-active k3s-agent"
done
remote "$srv" 'k3s kubectl wait --for=condition=Ready node/predictedu-app node/predictedu-db --timeout=90s; k3s kubectl get nodes'
