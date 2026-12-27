#!/bin/sh
# Runs a throwaway copy of the hotel website's code with this app on top. $1 = folder that holds public_html (not in this repo).
# Uses a new empty database, sends no email (sign-in codes land in merica-data/outbox.log) and never touches the real sites.
set -e
APP=$(cd "$(dirname "$0")/.." && pwd); W=$(mktemp -d); mkdir -p "$W/public_html"
cp -r "$1"/public_html/. "$W/public_html/"
cp "$APP/server/api/app.php" "$W/public_html/api/app.php"; cp "$APP/server/pms-api/app.php" "$W/public_html/pms/api/app.php"
mkdir -p "$W/public_html/app"; cp -r "$APP/dist-web/." "$W/public_html/app/"
export MERICA_ENV=development MERICA_ROOT="$W" PMS_ROOT="$W" PMS_DATA_DIR="$W/pms-data" PHP_CLI_SERVER_WORKERS=4 PMS_TEST_MAIL="$W/pms-mail.txt"
php "$W/public_html/pms/api/install.php" --seed-merica >&2
php "$W/public_html/pms/api/install.php" owner@example.com Owner >&2
echo "$W"
exec php -S 127.0.0.1:${PORT:-8099} -t "$W/public_html" >"$W/php.log" 2>&1
