"""Vendor Tool: Issue signed offline .lic files & copyable activation keys for HesabPro v3.0."""
from __future__ import annotations
import argparse
import base64
import datetime
import json
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ADMIN_DIR = Path(__file__).resolve().parent
PRIV_KEY_PATH = ADMIN_DIR / "keys" / "private_key.pem"
OUT_DIR = ADMIN_DIR / "issued_licenses"

CORE_MODS = ["pos", "inventory", "parties", "finance", "reports", "excel_io", "hardware_bridge"]

PACKAGE_MODULES = {
    "shop_pro": CORE_MODS + ["variants", "cheques", "installments", "loyalty", "a4_invoice"],
    "auto_parts_pro": CORE_MODS + ["variants", "serials", "multi_unit", "specs", "wholesale_tiers", "logistics", "cheques", "installments", "loyalty", "a4_invoice"],
    "digital_pro": CORE_MODS + ["variants", "serials", "specs", "wholesale_tiers", "cheques", "installments", "loyalty", "a4_invoice"],
    "cement_materials_pro": CORE_MODS + ["multi_unit", "specs", "wholesale_tiers", "logistics", "cheques", "installments", "a4_invoice"],
    "wholesale_pro": CORE_MODS + ["multi_unit", "expiry", "wholesale_tiers", "logistics", "cheques", "installments", "a4_invoice"],
    "petroleum_agri_pro": CORE_MODS + ["multi_unit", "expiry", "specs", "wholesale_tiers", "logistics", "cheques", "installments", "a4_invoice"],
    "restaurant_pro": CORE_MODS + ["recipes", "tables", "kitchen_print", "expiry", "cheques", "loyalty"],
    "icecream_juice_pro": CORE_MODS + ["variants", "expiry", "weighted_barcode", "recipes", "kitchen_print", "production", "cheques", "loyalty"],
    "protein_butcher_pro": CORE_MODS + ["multi_unit", "expiry", "weighted_barcode", "wholesale_tiers", "cheques", "loyalty"],
    "hypermarket_pro": CORE_MODS + ["multi_unit", "expiry", "weighted_barcode", "cheques", "loyalty"],
    "factory_pro": CORE_MODS + ["variants", "serials", "multi_unit", "expiry", "recipes", "production", "specs", "wholesale_tiers", "logistics", "cheques", "installments", "a4_invoice"],
    "services_pro": CORE_MODS + ["serials", "specs", "logistics", "cheques", "installments", "loyalty", "a4_invoice"],
    "ultimate_all": CORE_MODS + [
        "variants", "serials", "multi_unit", "expiry", "weighted_barcode", "recipes", "tables",
        "kitchen_print", "cheques", "installments", "loyalty", "wholesale_tiers", "logistics",
        "production", "specs", "a4_invoice"
    ],
}

def issue_license(
    customer: str,
    hwid: str,
    package: str = "ultimate_all",
    days_valid: int | None = None,
    support_until: str = "1406/10/01",
) -> tuple[Path, str]:
    if not PRIV_KEY_PATH.exists():
        raise FileNotFoundError("کلید خصوصی یافت نشد! ابتدا generate_keys.bat را اجرا کنید.")
    priv_key = serialization.load_pem_private_key(PRIV_KEY_PATH.read_bytes(), password=None)
    assert isinstance(priv_key, Ed25519PrivateKey)

    expires_at = None
    lic_type = "lifetime"
    if days_valid and days_valid > 0:
        lic_type = f"subscription_{days_valid}d"
        expires_at = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=days_valid)).replace(microsecond=0).isoformat()

    payload = {
        "customer": customer.strip(),
        "hwid": hwid.strip().upper(),
        "profile": package.replace("_pro", "") if package != "ultimate_all" else "all",
        "package": package,
        "modules": PACKAGE_MODULES.get(package, PACKAGE_MODULES["ultimate_all"]),
        "license_type": lic_type,
        "expires_at": expires_at,
        "support_until": support_until,
        "issued_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    sig_b64 = base64.b64encode(priv_key.sign(canonical)).decode("ascii")
    wrapper = {"payload": payload, "signature": sig_b64}
    raw_json = json.dumps(wrapper, ensure_ascii=False, indent=2)
    compact_key = base64.b64encode(json.dumps(wrapper, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).decode("ascii")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    safe_hwid = hwid.strip().upper().replace("*", "MASTER")
    out_file = OUT_DIR / f"license_{safe_hwid}.lic"
    out_file.write_text(raw_json, encoding="utf-8")
    return out_file, compact_key

def main() -> None:
    parser = argparse.ArgumentParser(description="HesabPro v3.0 Offline License Issuer")
    parser.add_argument("--customer", help="Customer / Store Name")
    parser.add_argument("--hwid", help="Customer HWID (or * for master test key)")
    parser.add_argument("--package", default="ultimate_all", choices=list(PACKAGE_MODULES.keys()))
    parser.add_argument("--days", type=int, default=0, help="Valid days (0 = lifetime)")
    parser.add_argument("--support", default="1406/10/01", help="Support end date")
    args = parser.parse_args()

    print("=== HesabPro v3.0 Offline License Issuer ===")
    customer = args.customer or input("Customer / Business Name: ").strip()
    hwid = args.hwid or input("Customer HWID (e.g. HP-XXXX-XXXX-XXXX): ").strip()
    if not args.customer:
        print("\nAvailable packages:")
        keys = list(PACKAGE_MODULES.keys())
        for idx, k in enumerate(keys, 1):
            print(f"  {idx}. {k}")
        pick = input("Choose package number or name [default: ultimate_all]: ").strip()
        if pick.isdigit() and 1 <= int(pick) <= len(keys):
            pkg = keys[int(pick) - 1]
        elif pick in PACKAGE_MODULES:
            pkg = pick
        else:
            pkg = "ultimate_all"
        days = int(input("Validity in days (0 = Lifetime): ").strip() or "0")
    else:
        pkg = args.package
        days = args.days

    out_file, compact_key = issue_license(customer, hwid, pkg, days or None, args.support)
    print("\n" + "=" * 62)
    print("LICENSE ISSUED SUCCESSFULLY!")
    print("License file (.lic):", out_file)
    print("\nCopyable Activation Code (send to customer via Telegram/WhatsApp):")
    print(compact_key)
    print("=" * 62)

if __name__ == "__main__":
    main()
