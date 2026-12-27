<?php
/* Encrypted daily backup of the hotel's live MySQL databases (rewards and staff system).
   Goes to public_html/api/backup.php. It reads the settings files that sit above public_html:
     merica-db.php       rewards database   (dsn, user, pass)
     pms-config.php      staff system       (PMS_DB_DSN, PMS_DB_USER, PMS_DB_PASS)
     merica-backup.php   return ['public_key' => '...', 'token' => '...', 'keep' => 30];

   Daily, from a Hostinger cron job:   php backup.php run
   Once, on a private computer:        php backup.php keygen      (keep the private key in a password manager, never on the server)
   To restore into an EMPTY database:  BACKUP_PRIVATE_KEY=... DB_DSN=... DB_USER=... DB_PASS=... php backup.php restore <file> <rewards|staff>

   Over the web it only hands the newest encrypted file to a caller that sends the token (see drive-copy.gs). The server
   holds only the public key, so a stolen copy, or the server itself, cannot open a backup. */
declare(strict_types=1);
const MAGIC = "MERICABK1", CHUNK = 65536;
$root = rtrim(getenv('MERICA_ROOT') ?: dirname(__DIR__, 2), '/');
$file = fn(string $n): array => is_file("$root/$n") ? (array)(require "$root/$n") : [];
$dir = "$root/merica-backups";
$newest = function () use ($dir): ?string { $a = glob("$dir/merica-*.bak") ?: []; sort($a); return $a ? end($a) : null; };

if (PHP_SAPI !== 'cli') {
  header('Cache-Control: no-store'); header('X-Robots-Tag: noindex');
  $want = (string)($file('merica-backup.php')['token'] ?? ''); $f = $newest();
  if (strlen($want) < 32 || !hash_equals($want, (string)($_SERVER['HTTP_X_BACKUP_TOKEN'] ?? ''))) { http_response_code(404); exit; }
  if (!$f) { http_response_code(503); exit('No backup yet'); }
  header('Content-Type: application/octet-stream'); header('Content-Length: ' . filesize($f));
  header('X-Backup-Name: ' . basename($f)); header('X-Backup-Time: ' . filemtime($f));
  readfile($f); exit;
}

function connect(string $dsn, ?string $user, ?string $pass): PDO {
  if (!str_starts_with($dsn, 'mysql:')) throw new RuntimeException('This backup is for MySQL databases.');
  return new PDO($dsn, $user, $pass, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_NUM, PDO::ATTR_STRINGIFY_FETCHES => true]);
}
/* Every table as JSON lines. The whole database is read as it was at one moment, while the hotel keeps working. */
function dump_db(PDO $p, string $name, callable $put): void {
  $p->exec('SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ'); $p->exec('START TRANSACTION WITH CONSISTENT SNAPSHOT');
  foreach ($p->query("SHOW FULL TABLES WHERE Table_type='BASE TABLE'")->fetchAll() as [$t]) {
    $put(['db' => $name, 'table' => $t, 'create' => $p->query("SHOW CREATE TABLE `$t`")->fetch()[1]]);
    $n = 0; $q = $p->query("SELECT * FROM `$t`");
    while ($r = $q->fetch()) { $put(['r' => array_map(fn($v) => $v === null ? null : base64_encode($v), $r)]); $n++; }
    $put(['end' => $t, 'rows' => $n]);
  }
  $p->exec('COMMIT');
}
function run(array $dbs, string $publicKey, string $dir, int $keep): string {
  if (!is_dir($dir) && !mkdir($dir, 0700, true)) throw new RuntimeException("Cannot create $dir");
  $name = "$dir/merica-" . gmdate('Ymd-His') . '.bak'; $out = fopen("$name.part", 'wb'); chmod("$name.part", 0600);
  $write = function (string $s) use ($out) { if (fwrite($out, $s) !== strlen($s)) throw new RuntimeException('The disk is full.'); };
  $key = sodium_crypto_secretstream_xchacha20poly1305_keygen(); [$st, $head] = sodium_crypto_secretstream_xchacha20poly1305_init_push($key);
  $write(MAGIC . sodium_crypto_box_seal($key, $publicKey) . $head);
  $gz = deflate_init(ZLIB_ENCODING_GZIP); $buf = '';
  $flush = function (bool $last = false) use (&$buf, &$st, $write) {
    while (strlen($buf) >= CHUNK || $last) {
      $part = substr($buf, 0, CHUNK); $buf = substr($buf, CHUNK); $end = $last && $buf === '';
      $c = sodium_crypto_secretstream_xchacha20poly1305_push($st, $part, '', $end ? SODIUM_CRYPTO_SECRETSTREAM_XCHACHA20POLY1305_TAG_FINAL : 0);
      $write(pack('N', strlen($c)) . $c); if ($end) return;
    }
  };
  $put = function (array $x) use ($gz, &$buf, $flush) { $buf .= deflate_add($gz, json_encode($x, JSON_THROW_ON_ERROR) . "\n", ZLIB_NO_FLUSH); $flush(); };
  foreach ($dbs as $n => $c) dump_db(connect(...$c), $n, $put);
  $put(['done' => true]); $buf .= deflate_add($gz, '', ZLIB_FINISH); $flush(true);
  fclose($out); rename("$name.part", $name);
  $all = glob("$dir/merica-*.bak"); sort($all); foreach (array_slice($all, 0, max(0, count($all) - max(1, $keep))) as $old) unlink($old);
  foreach (glob("$dir/*.part") as $old) if (filemtime($old) < time() - 86400) unlink($old);
  return $name;
}
/* Reads a backup back, line by line. Throws if it was cut short, changed, or the key is wrong. */
function lines(string $path, string $pair): Generator {
  $in = fopen($path, 'rb'); if (!$in || fread($in, strlen(MAGIC)) !== MAGIC) throw new RuntimeException('Not a Merica backup.');
  $key = sodium_crypto_box_seal_open(fread($in, 32 + SODIUM_CRYPTO_BOX_SEALBYTES), $pair);
  if ($key === false) throw new RuntimeException('This private key does not open this backup.');
  $st = sodium_crypto_secretstream_xchacha20poly1305_init_pull(fread($in, SODIUM_CRYPTO_SECRETSTREAM_XCHACHA20POLY1305_HEADERBYTES), $key);
  $gz = inflate_init(ZLIB_ENCODING_GZIP); $buf = ''; $final = false;
  while (!$final) {
    $h = fread($in, 4); if (strlen((string)$h) !== 4) throw new RuntimeException('The backup is cut short.');
    $len = unpack('N', $h)[1]; if ($len > CHUNK + 64) throw new RuntimeException('The backup is damaged.');
    $r = sodium_crypto_secretstream_xchacha20poly1305_pull($st, (string)stream_get_contents($in, $len));
    if ($r === false) throw new RuntimeException('The backup is damaged.');
    $final = $r[1] === SODIUM_CRYPTO_SECRETSTREAM_XCHACHA20POLY1305_TAG_FINAL; $buf .= inflate_add($gz, $r[0]);
    $from = 0; while (($nl = strpos($buf, "\n", $from)) !== false) { yield json_decode(substr($buf, $from, $nl - $from), true, 512, JSON_THROW_ON_ERROR); $from = $nl + 1; }
    $buf = substr($buf, $from);
  }
}
function restore(string $path, string $pair, string $which, PDO $p): array {
  if ($p->query('SHOW TABLES')->fetch()) throw new RuntimeException('The target database is not empty. Restore into a new one.');
  foreach (lines($path, $pair) as $x) $last = $x;                       // check the whole file before touching the database
  if (empty($last['done'])) throw new RuntimeException('The backup is not complete.');
  $p->exec("SET FOREIGN_KEY_CHECKS=0, SESSION sql_mode='NO_AUTO_VALUE_ON_ZERO'"); $n = []; $on = false; $ins = null;
  foreach (lines($path, $pair) as $x) {
    if (isset($x['db'])) { if ($on = $x['db'] === $which) { $p->exec($x['create']); $t = $x['table']; $n[$t] = 0; $ins = null; $p->beginTransaction(); } }
    elseif (!$on) continue;
    elseif (isset($x['r'])) { $ins ??= $p->prepare("INSERT INTO `$t` VALUES(" . implode(',', array_fill(0, count($x['r']), '?')) . ')'); $ins->execute(array_map(fn($v) => $v === null ? null : base64_decode($v), $x['r'])); $n[$t]++; }
    elseif (isset($x['end'])) { $p->commit(); if ($n[$t] !== $x['rows']) throw new RuntimeException("Rows are missing in $t."); $on = false; }
  }
  if (!$n) throw new RuntimeException("There is no \"$which\" database in this backup.");
  return $n;
}

try {
  switch ($argv[1] ?? '') {
    case 'keygen':
      $k = sodium_crypto_box_keypair();
      echo 'public_key  (goes in merica-backup.php): ' . base64_encode(sodium_crypto_box_publickey($k)) . "\nprivate key (password manager only):   " . base64_encode($k) . "\ntoken       (merica-backup.php and Google): " . bin2hex(random_bytes(32)) . "\n"; break;
    case 'run':
      $c = $file('merica-backup.php'); $r = $file('merica-db.php'); $s = $file('pms-config.php');
      $pub = base64_decode((string)($c['public_key'] ?? ''), true); if ($pub === false || strlen($pub) !== 32) throw new RuntimeException('merica-backup.php has no valid public_key.');
      if (empty($r['dsn']) || empty($s['PMS_DB_DSN'])) throw new RuntimeException('Both databases must be set in merica-db.php and pms-config.php.');
      $f = run(['rewards' => [$r['dsn'], $r['user'] ?? null, $r['pass'] ?? null], 'staff' => [$s['PMS_DB_DSN'], $s['PMS_DB_USER'] ?? null, $s['PMS_DB_PASS'] ?? null]], $pub, $dir, (int)($c['keep'] ?? 30));
      echo basename($f) . ' ' . filesize($f) . " bytes\n"; break;
    case 'restore':
      $pair = base64_decode((string)getenv('BACKUP_PRIVATE_KEY'), true); if ($pair === false || strlen($pair) !== SODIUM_CRYPTO_BOX_KEYPAIRBYTES) throw new RuntimeException('Set BACKUP_PRIVATE_KEY.');
      foreach (restore($argv[2] ?? '', $pair, $argv[3] ?? '', connect((string)getenv('DB_DSN'), getenv('DB_USER') ?: null, getenv('DB_PASS') ?: null)) as $t => $n) echo "$t $n\n"; break;
    default: fwrite(STDERR, "Use: backup.php keygen | run | restore <file> <rewards|staff>\n"); exit(2);
  }
} catch (Throwable $e) { fwrite(STDERR, 'Backup failed: ' . $e->getMessage() . "\n"); exit(1); }
