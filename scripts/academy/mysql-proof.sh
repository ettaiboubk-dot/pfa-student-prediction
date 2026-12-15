#!/usr/bin/env bash
# Sur le serveur K3s. Jeu synthétique uniquement. Aucune table existante remplacée.
set -euo pipefail
umask 077
k(){ k3s kubectl -n pfa "$@"; }
sql(){ k exec mysql-0 -- sh -ec 'export MYSQL_PWD="$MYSQL_ROOT_PASSWORD"; mysql -uroot -e "$1"' sh "$1"; }
case "$1" in
backup)
 sql "CREATE DATABASE proof; CREATE TABLE proof.scores(id INT PRIMARY KEY, grade INT); SET SESSION cte_max_recursion_depth=10001; INSERT INTO proof.scores WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM seq WHERE n<10000) SELECT n,MOD(n,21) FROM seq;"
 set -C
 k exec mysql-0 -- sh -ec 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --single-transaction --skip-add-drop-table --set-gtid-purged=OFF proof' > /root/proof.sql
 ;;
restore)
 test -s /root/proof.sql
 sql 'CREATE DATABASE restored'
 k exec -i mysql-0 -- sh -ec 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot restored' < /root/proof.sql
 sql 'CHECKSUM TABLE proof.scores,restored.scores; SELECT COUNT(*) FROM restored.scores;'
 ;;
bench)
 date -u
 k get pod mysql-0
 k get pvc
 k get sts mysql -o jsonpath='{.spec.template.spec.containers[0].resources}'
 echo
 sql 'SELECT VERSION(); CHECKSUM TABLE proof.scores,restored.scores; SELECT COUNT(*) AS total FROM restored.scores;'
 k exec mysql-0 -- sh -ec 'export MYSQL_PWD="$MYSQL_ROOT_PASSWORD"; { echo "SET @t=NOW(6);"; for i in $(seq 1 300); do echo "SELECT SUM(grade*grade+id) INTO @x FROM proof.scores;"; done; echo "SELECT TIMESTAMPDIFF(MICROSECOND,@t,NOW(6))/1000000 AS seconds_300_scans,@x AS result;"; } | mysql -uroot'
 ;;
scale)
 start=$(date +%s)
 k set resources statefulset/mysql --requests=cpu=500m,memory=768Mi --limits=cpu=1,memory=1280Mi
 k rollout status statefulset/mysql --timeout=100s
 echo rollout_seconds=$(($(date +%s)-start))
 ;;
*) echo "backup | restore | bench | scale"; exit 2 ;;
esac
