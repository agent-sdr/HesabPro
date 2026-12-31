"""Offline Ed25519 digital signature licensing with HWID & anti-rollback trial."""
from __future__ import annotations
import base64
import datetime
import hashlib
import json
import os
import platform
import subprocess
import uuid
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from .database import DATA_DIR, db_session
from .shamsi import utc_now_iso

LICENSE_FILE = DATA_DIR / "license.lic"
TRIAL_DAYS = 30

# IMPORTANT: Before commercial distribution, run license_admin/generate_keys.py
# and replace this PUBLIC_KEY_PEM with your newly generated public key!
EMBEDDED_PUBLIC_KEY_PEM = """-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAAt1OW4/3Pcn9/4w/Qm06wUC3VQxYXcR6+e7VOXLOMx0=
-----END PUBLIC KEY-----"""

ALL_MODULES = [
    "pos", "inventory", "parties", "finance", "reports",
    "variants", "serials", "multi_unit", "expiry", "weighted_barcode",
    "recipes", "tables", "kitchen_print", "cheques", "installments",
    "loyalty", "hardware_bridge", "excel_io"
]

def _run_cmd(cmd: list[str]) -> str:
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=3)
        return out.decode("utf-8", errors="ignore").strip()
    except Exception:
        return ""

def get_hardware_id() -> str:
    """Generate a stable, short Hardware ID (HWID) bound to motherboard + CPU."""
    parts = [platform.system(), platform.machine()]
    sys_name = platform.system().lower()
    if sys_name == "windows":
        mb = _run_cmd(["powershell", "-NoProfile", "-Command",
                       "(Get-CimInstance Win32_BaseBoard).SerialNumber"])
        cpu = _run_cmd(["powershell", "-NoProfile", "-Command",
                        "(Get-CimInstance Win32_Processor).ProcessorId"])
        cs_uuid = _run_cmd(["powershell", "-NoProfile", "-Command",
                            "(Get-CimInstance Win32_ComputerSystemProduct).UUID"])
        parts.extend([mb, cpu, cs_uuid])
    else:
        for p in ("/etc/machine-id", "/sys/class/dmi/id/product_uuid"):
            if os.path.exists(p):
                try:
                    parts.append(Path(p).read_text(errors="ignore").strip())
                except Exception:
                    pass
    if not any(parts[2:]):
        parts.append(str(uuid.getnode()))
    raw = "|".join(p.strip().upper() for p in parts if p)
    digest = hashlib.sha256(f"HESABPRO-HWID-V1::{raw}".encode("utf-8")).hexdigest().upper()
    return f"HP-{digest[0:4]}-{digest[4:8]}-{digest[8:12]}"

def _parse_iso(ts: str) -> datetime.datetime:
    dt = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt

def verify_license_payload(lic_text: str, current_hwid: str | None = None) -> tuple[bool, dict[str, Any], str]:
    """Verify Ed25519 signature & HWID of a .lic JSON/Base64 payload offline."""
    try:
        raw = lic_text.strip()
        if not raw.startswith("{"):
            raw = base64.b64decode(raw.encode("ascii")).decode("utf-8")
        wrapper = json.loads(raw)
        payload = wrapper["payload"]
        sig_b64 = wrapper["signature"]
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        signature = base64.b64decode(sig_b64.encode("ascii"))
        pub_key = serialization.load_pem_public_key(EMBEDDED_PUBLIC_KEY_PEM.encode("utf-8"))
        assert isinstance(pub_key, Ed25519PublicKey)
        pub_key.verify(signature, canonical)
    except Exception as exc:
        return False, {}, f"امضای دیجیتال لایسنس نامعتبر است یا فایل دستکاری شده است ({type(exc).__name__})."

    hwid = current_hwid or get_hardware_id()
    lic_hwid = str(payload.get("hwid", "")).strip().upper()
    if lic_hwid != "*" and lic_hwid != hwid.upper():
        return False, payload, f"این لایسنس متعلق به سیستم دیگری است (HWID سیستم شما: {hwid})."

    expires_at = payload.get("expires_at")
    if expires_at:
        try:
            exp_dt = _parse_iso(expires_at)
            if datetime.datetime.now(datetime.timezone.utc) > exp_dt:
                return False, payload, "اعتبار زمانی لایسنس به پایان رسیده است. برنامه در حالت فقط‌خواندنی (Read-Only) قرار گرفت."
        except Exception:
            return False, payload, "فرمت تاریخ انقضای لایسنس نامعتبر است."

    return True, payload, "لایسنس معتبر و فعال است."

def get_license_status() -> dict[str, Any]:
    """Evaluate active license, 30-day trial, clock-rollback guard & Read-Only state."""
    hwid = get_hardware_id()
    now = datetime.datetime.now(datetime.timezone.utc)
    clock_tampered = False

    with db_session() as conn:
        rows = {r["key"]: r["value"] for r in conn.execute(
            "SELECT key, value FROM settings WHERE key IN ('trial_started_at', 'last_seen_utc')"
        ).fetchall()}
        if "trial_started_at" not in rows:
            trial_start_str = utc_now_iso()
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('trial_started_at', ?)", (trial_start_str,))
        else:
            trial_start_str = rows["trial_started_at"]

        last_seen_str = rows.get("last_seen_utc")
        if last_seen_str:
            last_seen = _parse_iso(last_seen_str)
            if now + datetime.timedelta(hours=24) < last_seen:
                clock_tampered = True
        if not clock_tampered:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('last_seen_utc', ?)", (utc_now_iso(),))

    if LICENSE_FILE.exists():
        text = LICENSE_FILE.read_text(encoding="utf-8", errors="ignore")
        ok, payload, msg = verify_license_payload(text, hwid)
        if ok and not clock_tampered:
            return {
                "status": "licensed",
                "can_write": True,
                "hwid": hwid,
                "customer": payload.get("customer", "کاربر مجاز"),
                "profile": payload.get("profile", "all"),
                "modules": payload.get("modules", ALL_MODULES),
                "license_type": payload.get("license_type", "lifetime"),
                "expires_at": payload.get("expires_at"),
                "support_until": payload.get("support_until", "-"),
                "days_left": None,
                "message": msg,
            }
        elif clock_tampered:
            return {
                "status": "clock_tampered",
                "can_write": False,
                "hwid": hwid,
                "customer": payload.get("customer", ""),
                "modules": ALL_MODULES,
                "message": "تاریخ ساعت ویندوز به عقب برگردانده شده است. لطفاً تاریخ سیستم را اصلاح کنید.",
            }
        else:
            return {
                "status": "expired_or_invalid",
                "can_write": False,
                "hwid": hwid,
                "customer": payload.get("customer", ""),
                "modules": ALL_MODULES,
                "message": msg,
            }

    trial_start = _parse_iso(trial_start_str)
    elapsed_days = (now - trial_start).days
    days_left = max(0, TRIAL_DAYS - elapsed_days)
    if clock_tampered:
        return {
            "status": "clock_tampered",
            "can_write": False,
            "hwid": hwid,
            "customer": "نسخه آزمایشی",
            "modules": ALL_MODULES,
            "days_left": 0,
            "message": "تاریخ سیستم تغییر کرده است؛ برای ادامه استفاده لطفاً ساعت ویندوز را تنظیم یا لایسنس وارد کنید.",
        }
    if days_left > 0:
        return {
            "status": "trial",
            "can_write": True,
            "hwid": hwid,
            "customer": "نسخه آزمایشی ۳۰ روزه (تمام امکانات باز)",
            "profile": "all",
            "modules": ALL_MODULES,
            "license_type": "trial",
            "days_left": days_left,
            "message": f"{days_left} روز از دوره آزمایشی رایگان باقی مانده است.",
        }
    return {
        "status": "trial_expired",
        "can_write": False,
        "hwid": hwid,
        "customer": "دوره آزمایشی پایان یافت",
        "profile": "all",
        "modules": ALL_MODULES,
        "license_type": "readonly",
        "days_left": 0,
        "message": "دوره آزمایشی ۳۰ روزه به پایان رسید. دسترسی شما به گزارش‌ها و اکسل باز است (حالت فقط‌خواندنی)، اما برای ثبت فاکتور جدید لایسنس را فعال کنید.",
    }

def install_license(lic_text: str) -> dict[str, Any]:
    ok, payload, msg = verify_license_payload(lic_text)
    if not ok:
        raise ValueError(msg)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LICENSE_FILE.write_text(lic_text.strip(), encoding="utf-8")
    return get_license_status()
