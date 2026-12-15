#!/usr/bin/env bash
set -euo pipefail
cd "$HOME/pfa22/terraform"
source <(sed '/^if \[\[ \$1 == check/,$d' ~/cluster.sh)
db=$(jq -er .db.id <<<"$nodes")
vol=$(terraform output -raw mysql_volume | tr -d '-')
[[ $vol =~ ^vol[a-f0-9]+$ ]]
remote "$db" "vol=$vol; "'dev=/dev/disk/by-id/nvme-Amazon_Elastic_Block_Store_$vol
test -b "$dev"
test "$(blockdev --getsize64 "$dev")" = 10737418240
if ! mountpoint -q /srv/pfa; then
  test "$(lsblk -nr -o NAME "$dev" | wc -l)" -eq 1
  if ! blkid "$dev" >/dev/null; then
    test -z "$(wipefs -n --noheadings "$dev")"
    mkfs.ext4 -q -L PFA_MYSQL "$dev"
  fi
  test "$(blkid -s LABEL -o value "$dev")" = PFA_MYSQL
  mkdir -p /srv/pfa
  uuid=$(blkid -s UUID -o value "$dev")
  grep -q "^UUID=$uuid " /etc/fstab || echo "UUID=$uuid /srv/pfa ext4 defaults,nofail 0 2" >> /etc/fstab
  mount /srv/pfa
fi
test "$(findmnt -no SOURCE /srv/pfa)" = "$(readlink -f "$dev")"
mkdir -p /srv/pfa/mysql
findmnt /srv/pfa'
remote "$srv" 'k3s kubectl get namespace pfa >/dev/null 2>&1 || k3s kubectl create namespace pfa
if ! k3s kubectl -n pfa get secret mysql-env >/dev/null 2>&1; then
  { echo MYSQL_ROOT_PASSWORD=$(openssl rand -hex 32); echo MYSQL_PASSWORD=$(openssl rand -hex 32); echo MYSQL_USER=pfa; echo MYSQL_DATABASE=pfa; } | k3s kubectl -n pfa create secret generic mysql-env --from-env-file=/dev/stdin
fi'
remote "$srv" "echo $(base64 -w0 ~/mysql.yaml) | base64 -d | k3s kubectl apply -f -; k3s kubectl -n pfa get pvc"
