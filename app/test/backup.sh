#!/bin/sh
# Backs up two MySQL databases, restores them into empty ones and compares every table. Needs a local MySQL/MariaDB:
#   SOCK=<socket> PORT=<port> DBUSER=<user> DBPASS=<password> sh test/backup.sh <rewards db> <staff db>
# The user needs rights on both and on bk_rewards and bk_staff, which this test drops and creates.
set -e
B=$(cd "$(dirname "$0")/../server/backup" && pwd)/backup.php; W=$(mktemp -d); export MERICA_ROOT="$W"; mkdir -p "$W/public_html/api"; cp "$B" "$W/public_html/api/"
D="mysql:host=127.0.0.1;port=$PORT;charset=utf8mb4;dbname="; K=$(php "$B" keygen); g() { echo "$K" | grep "^$1" | sed 's/.*: *//'; }
PRIV=$(g private); TOK=$(g token)
echo "<?php return ['dsn'=>'$D$1','user'=>'$DBUSER','pass'=>'$DBPASS'];" > "$W/merica-db.php"
echo "<?php return ['PMS_DB_DSN'=>'$D$2','PMS_DB_USER'=>'$DBUSER','PMS_DB_PASS'=>'$DBPASS'];" > "$W/pms-config.php"
echo "<?php return ['public_key'=>'$(g public_key)','token'=>'$TOK','keep'=>2];" > "$W/merica-backup.php"
sql() { mariadb -S "$SOCK" -N -e "$1"; }
for i in 1 2 3; do php "$B" run >/dev/null; sleep 1; done
[ "$(ls "$W/merica-backups" | wc -l)" = 2 ] && echo "ok keeps only the newest"
F=$(ls "$W"/merica-backups/*.bak | tail -1); ! grep -aq "CREATE TABLE" "$F" && echo "ok contents are not readable"
sql "DROP DATABASE IF EXISTS bk_rewards; DROP DATABASE IF EXISTS bk_staff; CREATE DATABASE bk_rewards; CREATE DATABASE bk_staff"
export DB_USER="$DBUSER" DB_PASS="$DBPASS"
r() { BACKUP_PRIVATE_KEY="$1" DB_DSN="$D$3" php "$B" restore "$2" "$4"; }
! r "$(php "$B" keygen | grep ^private | sed 's/.*: *//')" "$F" bk_rewards rewards 2>/dev/null && echo "ok wrong key is refused"
head -c -20 "$F" > "$W/cut.bak"; ! r "$PRIV" "$W/cut.bak" bk_rewards rewards 2>/dev/null && [ -z "$(sql 'SHOW TABLES IN bk_rewards')" ] && echo "ok a cut-off file is refused and changes nothing"
r "$PRIV" "$F" bk_rewards rewards >/dev/null; r "$PRIV" "$F" bk_staff staff >/dev/null
! r "$PRIV" "$F" bk_staff staff 2>/dev/null && echo "ok a database with data in it is refused"
sums() { for t in $(sql "SHOW TABLES IN $1"); do sql "CHECKSUM TABLE $1.$t" | sed "s/^$1\.//"; done; }
for p in "$1 bk_rewards" "$2 bk_staff"; do set -- $p; sums $1 > "$W/a"; sums $2 > "$W/b"; [ -s "$W/a" ]; cmp "$W/a" "$W/b"; echo "ok $(wc -l < "$W/a") tables match in $2"; done
php -S 127.0.0.1:8097 -t "$W/public_html" >/dev/null 2>&1 & S=$!; sleep 1; U=http://127.0.0.1:8097/api/backup.php
[ "$(curl -s -o /dev/null -w '%{http_code}' $U)" = 404 ] && [ "$(curl -s -o /dev/null -w '%{http_code}' -H 'X-Backup-Token: x' $U)" = 404 ] && echo "ok no token, no file"
curl -s -H "X-Backup-Token: $TOK" $U | cmp - "$F" && echo "ok download matches"; kill $S; rm -r "$W"
