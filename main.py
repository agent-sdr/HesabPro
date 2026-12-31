"""HesabPro Desktop Entrypoint: Starts local FastAPI server + PyWebView desktop window + auto-backup on exit."""
from __future__ import annotations
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

# Support PyInstaller bundled paths
if getattr(sys, "frozen", False):
    ROOT_DIR = Path(sys.executable).resolve().parent
else:
    ROOT_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT_DIR))

import uvicorn
from backend import database as db
from backend import hardware
from backend.api import app

def _wait_for_port(host: str, port: int, timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.15)
    return False

def _run_server(host: str, port: int) -> None:
    uvicorn.run(app, host=host, port=port, log_level="warning")

def main() -> None:
    db.init_db()
    cfg = hardware.load_config()
    host = cfg.get("server_host", "0.0.0.0")
    port = int(cfg.get("server_port", 8765))
    local_url = f"http://127.0.0.1:{port}"
    lan_url = f"http://{hardware.get_local_lan_ip()}:{port}"

    print("=" * 56)
    print("  HesabPro - نرم‌افزار حسابداری جامع چندصنفی")
    print(f"  دسترسی روی همین سیستم : {local_url}")
    print(f"  دسترسی شبکه وای‌فای   : {lan_url}")
    print("  ورود پیش‌فرض مدیر     : admin / 1234")
    print("=" * 56)

    srv_thread = threading.Thread(target=_run_server, args=(host, port), daemon=True)
    srv_thread.start()
    _wait_for_port("127.0.0.1", port)

    use_webview = bool(cfg.get("open_desktop_window", True)) and ("--browser" not in sys.argv)
    if use_webview:
        try:
            import webview  # type: ignore
            window = webview.create_window(
                title="حساب‌پرو | سیستم جامع حسابداری و صندوق فروش",
                url=local_url,
                width=1280,
                height=800,
                min_size=(960, 620),
                text_select=True,
            )
            webview.start()
        except Exception as exc:
            print(f"[Info] پنجره دسکتاپ PyWebView در دسترس نبود ({exc})؛ باز کردن در مرورگر...")
            webbrowser.open(local_url)
            try:
                while srv_thread.is_alive():
                    time.sleep(1)
            except KeyboardInterrupt:
                pass
    else:
        webbrowser.open(local_url)
        try:
            while srv_thread.is_alive():
                time.sleep(1)
        except KeyboardInterrupt:
            pass

    # Automatic crash-safe backup on clean exit
    try:
        bkp = db.create_safe_backup(prefix="auto_exit")
        print(f"[Backup] بکاپ خودکار ذخیره شد: {bkp.name}")
    except Exception as exc:
        print(f"[Backup Warning] {exc}")

if __name__ == "__main__":
    main()
