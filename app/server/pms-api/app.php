<?php
/* Merica app gateway for room status and repairs. Same idea as /api/app.php: the app sends its PMS sign-in as a token
   instead of a cookie. Only the few actions the app uses are open here; guests, folios, payments, rates and settings are not. */
const APP_ORIGINS = ['capacitor://localhost', 'https://localhost'];
const APP_ACTIONS = ['login', 'logout', 'forgot', 'me', 'hk_board', 'hk_set', 'wo_list', 'wo_save'];
$origin = (string)($_SERVER['HTTP_ORIGIN'] ?? '');
header('Vary: Origin');
if (in_array($origin, APP_ORIGINS, true)) {
  header("Access-Control-Allow-Origin: $origin");
  header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
  header('Access-Control-Allow-Headers: Content-Type, X-PMS, X-Idem, X-Merica-Token');
  header('Access-Control-Max-Age: 600');
}
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'OPTIONS') { http_response_code(204); exit; }
$do = (string)($_GET['a'] ?? '');
if (!in_array($do, APP_ACTIONS, true)) { http_response_code(404); header('Content-Type: application/json'); echo '{"ok":false,"error":"Not available in the app."}'; exit; }

unset($_COOKIE['pms_s']);
$tok = (string)($_SERVER['HTTP_X_MERICA_TOKEN'] ?? '');
if (preg_match('/^[a-f0-9]{64}$/', $tok)) $_COOKIE['pms_s'] = $tok;

ob_start(function (string $body) use ($do): string {
  $new = null;
  foreach (headers_list() as $h) if (preg_match('/^Set-Cookie:\s*pms_s=([a-f0-9]{64});/i', $h, $m)) $new = $m[1];
  header_remove('Set-Cookie');
  $j = json_decode($body, true);
  if (!is_array($j) || empty($j['ok'])) return $body;
  if ($new !== null) $j['token'] = $new;
  if ($do === 'hk_board') {   // the app shows room status only: guest names never leave the server
    foreach ($j['rooms'] as &$r) $r = array_intersect_key($r, array_flip(['id', 'number', 'floor', 'room_type', 'hk_status', 'out_of_order', 'oo_reason']));
    unset($r);
    foreach ($j['tasks'] as &$t) $t = array_intersect_key($t, array_flip(['id', 'room_id', 'number', 'kind', 'status', 'assignee', 'notes']));
    unset($t);
  }
  return json_encode($j, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_PRESERVE_ZERO_FRACTION);
});
require __DIR__ . '/api.php';
