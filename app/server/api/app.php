<?php
/* Merica app gateway for guests and the rewards desk. The app is not on the website's own address, so the website's
   sign-in cookie does not reach it. This file lets the app use the same rewards API with a token kept in the phone's
   secure storage. It changes nothing for the website: it wraps rewards.php and adds two actions the app needs.
     POST/GET /api/app.php?action=...      header X-Merica-Token: <token>   (POST also needs X-Merica: 1)
     action=offers           dated offers from /assets/offers.js, so an offer is written in one place
     action=delete_account   the member deletes their own account (required by the App Store and Google Play)
   Everything else goes to rewards.php unchanged. */
declare(strict_types=0);
const APP_ORIGINS = ['capacitor://localhost', 'https://localhost'];   // the iPhone app, the Android app
$origin = (string)($_SERVER['HTTP_ORIGIN'] ?? '');
header('Vary: Origin');
if (in_array($origin, APP_ORIGINS, true)) {
  header("Access-Control-Allow-Origin: $origin");
  header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
  header('Access-Control-Allow-Headers: Content-Type, X-Merica, X-Merica-Token');
  header('Access-Control-Max-Age: 600');
}
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'OPTIONS') { http_response_code(204); exit; }

/* Only the token header signs the app in; a website cookie in the same browser is ignored here. */
unset($_COOKIE['mr_s']);
$tok = (string)($_SERVER['HTTP_X_MERICA_TOKEN'] ?? '');
if (preg_match('/^[a-f0-9]{64}$/', $tok)) $_COOKIE['mr_s'] = $tok;

/* rewards.php answers a sign-in with a cookie: hand the same value to the app in the JSON and drop the cookie. */
ob_start(function (string $body): string {
  $new = null;
  foreach (headers_list() as $h) if (preg_match('/^Set-Cookie:\s*mr_s=([a-f0-9]{64});/i', $h, $m)) $new = $m[1];
  header_remove('Set-Cookie');
  if ($new === null) return $body;
  $j = json_decode($body, true);
  if (!is_array($j) || empty($j['ok'])) return $body;
  $j['token'] = $new;
  header_remove('Content-Length');
  return json_encode($j, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
});

$do = (string)($_GET['action'] ?? '');

if ($do === 'offers') {
  header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: public, max-age=300');
  $js = (string)@file_get_contents(__DIR__ . '/../assets/offers.js'); $list = [];
  if (preg_match('/var OFFERS = \[(.*?)\n\s*\];/s', $js, $m)) {
    foreach (explode("\n", $m[1]) as $line) {
      if (preg_match('~^\s*//~', $line)) continue;
      $o = [];
      foreach (['from', 'to', 'title', 'text'] as $k) if (preg_match("/\\b$k:\\s*(?:'((?:[^'\\\\]|\\\\.)*)'|\"((?:[^\"\\\\]|\\\\.)*)\")/", $line, $v)) $o[$k] = stripslashes($v[1] !== '' ? $v[1] : ($v[2] ?? ''));
      if (count($o) === 4 && preg_match('/^\d{4}-\d{2}-\d{2}$/', $o['from']) && preg_match('/^\d{4}-\d{2}-\d{2}$/', $o['to'])) $list[] = $o;
    }
  }
  echo json_encode(['ok' => true, 'offers' => $list], JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE); exit;
}

if ($do === 'delete_account') {
  require_once __DIR__ . '/_lib.php';
  header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store');
  $say = function (int $code, array $d) { http_response_code($code); echo json_encode($d, JSON_UNESCAPED_SLASHES); exit; };
  if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST' || ($_SERVER['HTTP_X_MERICA'] ?? '') !== '1') $say(403, ['ok' => false, 'error' => 'Bad request']);
  try {
    $s = current_session(); if (!$s || !$s['member_id']) $say(401, ['ok' => false, 'error' => 'Please sign in.']);
    $in = json_decode((string)file_get_contents('php://input'), true) ?: [];
    if (($in['confirm'] ?? '') !== 'DELETE') $say(400, ['ok' => false, 'error' => 'Please confirm first.']);
    delete_member((int)$s['member_id']);
    $say(200, ['ok' => true]);
  } catch (Throwable $e) { error_log('app.php delete_account: ' . $e->getMessage()); $say(500, ['ok' => false, 'error' => 'Something went wrong. Please try again or call 903-873-7500.']); }
}

/* Removes everything that says who the member is. Dates, nights and room charges stay, without a name, because the
   hotel needs them for its tax records and points reports. */
function delete_member(int $id): void {
  $p = db(); $p->beginTransaction();
  try {
    $p->prepare('UPDATE members SET points=points WHERE id=?')->execute([$id]);          // write lock before reading the balance
    $m = $p->query("SELECT * FROM members WHERE id=$id")->fetch(); if (!$m) { $p->rollBack(); return; }
    if ((int)$m['points'] !== 0) add_ledger($id, 'expire', -(int)$m['points'], 'Account deleted by the member', '', 'member');
    $p->prepare("UPDATE redemptions SET status='cancelled', used_at=?, used_by='account deleted' WHERE member_id=? AND status='issued' AND company_id IS NULL")->execute([now(), $id]);
    $p->prepare("UPDATE stays SET guest_email='', guest_name='' WHERE member_id=? OR lower(guest_email)=?")->execute([$id, strtolower($m['email'])]);
    $p->prepare("UPDATE stays SET status='rejected', reason='Account deleted by the member' WHERE member_id=? AND status='pending'")->execute([$id]);
    $name = trim($m['first_name'] . ' ' . $m['last_name']);
    foreach (array_filter([$m['email'], $name !== '' && str_contains($name, ' ') ? $name : '']) as $who) {
      $p->prepare("UPDATE audit SET target=replace(target,?,'[deleted]'), detail=replace(detail,?,'[deleted]') WHERE target LIKE ? OR detail LIKE ?")->execute([$who, $who, "%$who%", "%$who%"]);
      $p->prepare("UPDATE approvals SET summary=replace(summary,?,'[deleted]') WHERE summary LIKE ?")->execute([$who, "%$who%"]);
    }
    $p->prepare('DELETE FROM codes WHERE email=?')->execute([$m['email']]);
    $p->prepare('DELETE FROM email_log WHERE member_id=?')->execute([$id]);
    $p->prepare('DELETE FROM sessions WHERE member_id=?')->execute([$id]);
    $p->prepare("UPDATE members SET email=?, first_name='', last_name='', phone='', zip='', birthday='', marketing=0, notes='', referral_code=?, referred_by=NULL, company_id=NULL, company_admin=0, tier_override=NULL, mail_state=NULL WHERE id=?")
      ->execute(["deleted-$id@deleted.invalid", "DEL$id", $id]);
    audit('member', 'account_deleted', "member:$id");
    $p->commit();
  } catch (Throwable $e) { if ($p->inTransaction()) $p->rollBack(); throw $e; }
}

require __DIR__ . '/rewards.php';
