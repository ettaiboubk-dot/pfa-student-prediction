#!/usr/bin/env bash
# On the K3s server. Requires aws, openssl and a role allowing ECR pulls.
set -euo pipefail
umask 077
registry=$1
release=$2
[[ "$registry" =~ ^[0-9]{12}\.dkr\.ecr\.(us-east-1|us-west-2)\.amazonaws\.com$ ]]
[[ "$release" =~ ^[0-9a-f]{7,40}$ ]]
region=$(cut -d. -f4 <<<"$registry")
k(){ k3s kubectl -n pfa "$@"; }
k wait --for=condition=Ready pod/mysql-0 --timeout=120s
aws ecr get-login-password --region "$region" | python3 -c 'import sys,base64,json
p=sys.stdin.read().strip()
if not p: sys.exit(1)
print(json.dumps({"auths":{sys.argv[1]:{"auth":base64.b64encode(("AWS:"+p).encode()).decode()}}}))' "$registry" |
k create secret generic ecr --type=kubernetes.io/dockerconfigjson --from-file=.dockerconfigjson=/dev/stdin --dry-run=client -o yaml | k apply --server-side -f -
if ! k get secret api-env >/dev/null 2>&1; then
  dbpass=$(k get secret mysql-env -o jsonpath='{.data.MYSQL_PASSWORD}' | base64 -d)
  [[ "$dbpass" =~ ^[a-f0-9]{64}$ ]]
  { printf 'DATABASE_URL=mysql+pymysql://pfa:%s@mysql/pfa\n' "$dbpass"; echo SECRET_KEY=$(openssl rand -hex 32); } | k create secret generic api-env --from-env-file=/dev/stdin
  unset dbpass
fi
if ! k get secret bootstrap-admin >/dev/null 2>&1; then
  { echo ADMIN_EMAIL=admin@example.org; echo ADMIN_PASSWORD=$(openssl rand -hex 24); } | k create secret generic bootstrap-admin --from-env-file=/dev/stdin
fi
render(){ sed -e "s/REGISTRY/$registry/g" -e "s/RELEASE/$release/g" "$1"; }
if ! k get job "init-$release" >/dev/null 2>&1; then
  render init.yaml | k create -f -
fi
k wait --for=condition=complete "job/init-$release" --timeout=250s
declare -A previous
for name in api web; do
 previous[$name]=$(k get deploy "$name" -o jsonpath='{.spec.template.spec.containers[0].image}' --ignore-not-found)
done
rollback(){
 trap - ERR
 for name in api web; do
   if [[ -n "${previous[$name]}" ]]; then
     k set image deploy/"$name" "$name=${previous[$name]}" || echo "Rollback failed: $name" >&2
     k rollout status deploy/"$name" --timeout=180s || echo "Check $name" >&2
   else
     echo "Initial release: no previous $name image" >&2
   fi
 done
 exit 1
}
trap rollback ERR
render application.yaml | k apply -f -
for name in api web; do k rollout status deployment/"$name" --timeout=240s; done
web=$(k get svc web -o jsonpath='{.spec.clusterIP}')
curl -fsS --max-time 10 "http://$web/" -o /dev/null
curl -fsS --max-time 10 "http://$web/api/health/ready" | python3 -c 'import sys,json; s=json.load(sys.stdin);sys.exit(0 if s.get("status")=="ok" and s.get("service")=="pfa-student" else 1)'
trap - ERR
k get deploy
