"""Generate a fresh commercial Ed25519 keypair and auto-inject Public Key into backend/license_manager.py."""
from __future__ import annotations
import base64
import re
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ADMIN_DIR = Path(__file__).resolve().parent
KEYS_DIR = ADMIN_DIR / "keys"
LICENSE_MGR = ADMIN_DIR.parent / "backend" / "license_manager.py"

def main() -> None:
    KEYS_DIR.mkdir(parents=True, exist_ok=True)
    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()

    priv_pem = priv.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode("utf-8")
    pub_pem = pub.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8").strip()

    raw_seed = priv.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    raw_pub = pub.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    php_sodium_b64 = base64.b64encode(raw_seed + raw_pub).decode("ascii")

    (KEYS_DIR / "private_key.pem").write_text(priv_pem, encoding="utf-8")
    (KEYS_DIR / "public_key.pem").write_text(pub_pem + "\n", encoding="utf-8")
    (KEYS_DIR / "php_sodium_secret.b64").write_text(php_sodium_b64, encoding="utf-8")

    # Automatically update EMBEDDED_PUBLIC_KEY_PEM in backend/license_manager.py
    if LICENSE_MGR.exists():
        content = LICENSE_MGR.read_text(encoding="utf-8")
        new_content = re.sub(
            r'EMBEDDED_PUBLIC_KEY_PEM\s*=\s*"""[\s\S]*?"""',
            f'EMBEDDED_PUBLIC_KEY_PEM = """{pub_pem}"""',
            content,
            count=1,
        )
        LICENSE_MGR.write_text(new_content, encoding="utf-8")
        print("[OK] کلید عمومی جدید با موفقیت داخل backend/license_manager.py تزریق شد.")

    print("[OK] کلید خصوصی شما ذخیره شد در:", KEYS_DIR / "private_key.pem")
    print("[OK] کلید مخصوص پنل PHP ذخیره شد در:", KEYS_DIR / "php_sodium_secret.b64")
    print("⚠️  کلید خصوصی را جای امن نگه دارید و هرگز همراه فایل برنامه به مشتری ندهید!")

if __name__ == "__main__":
    main()
