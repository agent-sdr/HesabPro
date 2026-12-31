<?php
/**
 * HesabPro v3.0 Web License Issuer Panel (PHP 8.1+ with built-in Sodium Ed25519)
 * کلید داخل license_admin/keys/php_sodium_secret.b64 را کنار پنل قرار دهید
 * و رمز $ADMIN_PASS را حتماً تغییر دهید!
 */
declare(strict_types=1);
session_start();

$ADMIN_PASS = getenv('HESABPRO_ADMIN_PASS') ?: 'CHANGE_ME_BEFORE_DEPLOY';
$SODIUM_SECRET_B64 = trim(@file_get_contents(__DIR__ . '/../keys/php_sodium_secret.b64') ?: '');

$CORE = ['pos','inventory','parties','finance','reports','excel_io','hardware_bridge'];
$PACKAGES = [
    'ultimate_all'         => array_merge($CORE, ['variants','serials','multi_unit','expiry','weighted_barcode','recipes','tables','kitchen_print','cheques','installments','loyalty','wholesale_tiers','logistics','production','specs','a4_invoice']),
    'shop_pro'             => array_merge($CORE, ['variants','cheques','installments','loyalty','a4_invoice']),
    'auto_parts_pro'       => array_merge($CORE, ['variants','serials','multi_unit','specs','wholesale_tiers','logistics','cheques','installments','loyalty','a4_invoice']),
    'digital_pro'          => array_merge($CORE, ['variants','serials','specs','wholesale_tiers','cheques','installments','loyalty','a4_invoice']),
    'cement_materials_pro' => array_merge($CORE, ['multi_unit','specs','wholesale_tiers','logistics','cheques','installments','a4_invoice']),
    'wholesale_pro'        => array_merge($CORE, ['multi_unit','expiry','wholesale_tiers','logistics','cheques','installments','a4_invoice']),
    'petroleum_agri_pro'   => array_merge($CORE, ['multi_unit','expiry','specs','wholesale_tiers','logistics','cheques','installments','a4_invoice']),
    'restaurant_pro'       => array_merge($CORE, ['recipes','tables','kitchen_print','expiry','cheques','loyalty']),
    'icecream_juice_pro'   => array_merge($CORE, ['variants','expiry','weighted_barcode','recipes','kitchen_print','production','cheques','loyalty']),
    'protein_butcher_pro'  => array_merge($CORE, ['multi_unit','expiry','weighted_barcode','wholesale_tiers','cheques','loyalty']),
    'hypermarket_pro'      => array_merge($CORE, ['multi_unit','expiry','weighted_barcode','cheques','loyalty']),
    'factory_pro'          => array_merge($CORE, ['variants','serials','multi_unit','expiry','recipes','production','specs','wholesale_tiers','logistics','cheques','installments','a4_invoice']),
    'services_pro'         => array_merge($CORE, ['serials','specs','logistics','cheques','installments','loyalty','a4_invoice']),
];

if (isset($_POST['login_pass'])) {
    if (hash_equals($ADMIN_PASS, (string)$_POST['login_pass'])) {
        $_SESSION['hp_admin'] = true;
    } else {
        $err = 'رمز ورود اشتباه است.';
    }
}
if (isset($_GET['logout'])) {
    session_destroy();
    header('Location: index.php');
    exit;
}

$generatedKey = '';
$generatedJson = '';
if (!empty($_SESSION['hp_admin']) && $_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['hwid'])) {
    if (!function_exists('sodium_crypto_sign_detached') || $SODIUM_SECRET_B64 === '') {
        $err = 'اکستنشن sodium یا فایل کلید php_sodium_secret.b64 موجود نیست.';
    } else {
        $pkg = $_POST['package'] ?? 'ultimate_all';
        $days = (int)($_POST['days'] ?? 0);
        $expiresAt = $days > 0 ? gmdate('Y-m-d\TH:i:s+00:00', time() + $days * 86400) : null;
        $payload = [
            'customer'      => trim((string)$_POST['customer']),
            'expires_at'    => $expiresAt,
            'hwid'          => strtoupper(trim((string)$_POST['hwid'])),
            'issued_at'     => gmdate('Y-m-d\TH:i:s+00:00'),
            'license_type'  => $days > 0 ? "subscription_{$days}d" : 'lifetime',
            'modules'       => $PACKAGES[$pkg] ?? $PACKAGES['ultimate_all'],
            'package'       => $pkg,
            'profile'       => $pkg === 'ultimate_all' ? 'all' : str_replace('_pro', '', $pkg),
            'support_until' => trim((string)($_POST['support_until'] ?? '1406/10/01')),
        ];
        ksort($payload);
        $canonical = json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        $secretKey = base64_decode($SODIUM_SECRET_B64, true);
        $sig = base64_encode(sodium_crypto_sign_detached($canonical, $secretKey));
        $wrapper = ['payload' => $payload, 'signature' => $sig];
        $generatedJson = json_encode($wrapper, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES);
        $generatedKey = base64_encode(json_encode($wrapper, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
    }
}
?>
<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>پنل صدور لایسنس حساب‌پرو نسخه ۳</title>
<style>
body{font-family:tahoma,sans-serif;background:#0f172a;color:#e2e8f0;margin:0;padding:24px}
.card{max-width:720px;margin:0 auto;background:#1e293b;border-radius:14px;padding:24px;border:1px solid #334155}
input,select,textarea{width:100%;box-sizing:border-box;padding:10px;border-radius:8px;border:1px solid #475569;background:#0f172a;color:#fff;margin:6px 0 14px;font-family:inherit}
button{background:#2563eb;color:#fff;border:0;padding:11px 20px;border-radius:8px;cursor:pointer;font-weight:bold}
.err{background:#7f1d1d;padding:10px;border-radius:8px;margin-bottom:12px}
.ok{background:#064e3b;padding:12px;border-radius:8px;margin-top:16px}
</style>
</head>
<body>
<div class="card">
  <h2>🔐 پنل فروشنده و صدور لایسنس حساب‌پرو (نسخه جامع تمام مشاغل)</h2>
  <?php if (!empty($err)): ?><div class="err"><?= htmlspecialchars($err) ?></div><?php endif; ?>
  <?php if (empty($_SESSION['hp_admin'])): ?>
    <form method="post">
      <label>رمز ورود مدیر پنل:</label>
      <input type="password" name="login_pass" required autofocus>
      <button type="submit">ورود</button>
    </form>
  <?php else: ?>
    <form method="post">
      <label>نام کسب‌وکار / مشتری:</label>
      <input name="customer" required placeholder="مثال: مصالح و سیمان دز / قطعات یدکی پارس">
      <label>کد سخت‌افزاری مشتری (HWID):</label>
      <input name="hwid" required placeholder="HP-XXXX-XXXX-XXXX" dir="ltr">
      <label>پکیج صنفی خریداری‌شده:</label>
      <select name="package">
        <option value="ultimate_all">پکیج جامع تمام مشاغل و کارخانه‌ها (Ultimate)</option>
        <option value="auto_parts_pro">قطعات خودرو، یدکی و اسپرت</option>
        <option value="cement_materials_pro">سیمان‌فروشی، مصالح ساختمانی و شرکتی</option>
        <option value="wholesale_pro">فروش عمده، بنکداری و پخش مویرگی</option>
        <option value="petroleum_agri_pro">فرآورده‌های نفتی، روغن موتور و کشاورزی</option>
        <option value="digital_pro">محصولات دیجیتال، موبایل و کامپیوتر</option>
        <option value="factory_pro">کارخانه، خط تولید و کارگاه صنعتی</option>
        <option value="protein_butcher_pro">سوپر پروتئینی، قصابی و میوه‌فروشی</option>
        <option value="icecream_juice_pro">بستنی‌فروشی، آبمیوه و قنادی</option>
        <option value="restaurant_pro">رستوران، کافه و فست‌فود</option>
        <option value="hypermarket_pro">هایپرمارکت و سوپرمارکت</option>
        <option value="shop_pro">شاپ، پوشاک و خرده‌فروشی</option>
        <option value="services_pro">تعمیرگاه، خدمات فنی و پیمانکاری</option>
      </select>
      <label>تعداد روز اعتبار (0 = دائمی):</label>
      <input type="number" name="days" value="0" min="0">
      <label>تاریخ پایان پشتیبانی:</label>
      <input name="support_until" value="1406/10/01" dir="ltr">
      <button type="submit">صدور لایسنس آفلاین</button>
      <a href="?logout=1" style="color:#94a3b8;margin-right:16px;text-decoration:none">خروج</a>
    </form>
    <?php if ($generatedKey): ?>
      <div class="ok">
        <strong>✅ کد فعال‌سازی آماده ارسال به مشتری:</strong>
        <textarea rows="4" dir="ltr" onclick="this.select()"><?= htmlspecialchars($generatedKey) ?></textarea>
        <strong>محتوای فایل .lic:</strong>
        <textarea rows="8" dir="ltr" onclick="this.select()"><?= htmlspecialchars($generatedJson) ?></textarea>
      </div>
    <?php endif; ?>
  <?php endif; ?>
</div>
</body>
</html>
