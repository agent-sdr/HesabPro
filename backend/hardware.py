"""Peripheral hardware bridge: Thermal Printers (ESC/POS), Label Printers (TSPL/ZPL),
Bank POS Terminals (LAN/COM), Cash Drawer, Scale Weighted Barcodes & Local Wi-Fi Discovery."""
from __future__ import annotations
import json
import platform
import socket
import subprocess
from pathlib import Path
from typing import Any

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"

DEFAULT_CONFIG: dict[str, Any] = {
    "server_host": "0.0.0.0",
    "server_port": 8765,
    "open_desktop_window": True,
    "receipt_printer": {
        "mode": "html_print",  # html_print | network_escpos | windows_raw
        "paper_width_mm": 80,
        "windows_printer_name": "",
        "ip": "192.168.1.200",
        "port": 9100,
        "open_drawer_on_cash": True,
    },
    "kitchen_printer": {
        "enabled": False,
        "mode": "html_print",  # html_print | network_escpos | windows_raw
        "windows_printer_name": "",
        "ip": "192.168.1.201",
        "port": 9100,
    },
    "bar_printer": {
        "enabled": False,
        "mode": "html_print",
        "windows_printer_name": "",
        "ip": "192.168.1.202",
        "port": 9100,
    },
    "label_printer": {
        "mode": "html_svg",  # html_svg | tspl_network | tspl_windows | zpl_network
        "width_mm": 50,
        "height_mm": 30,
        "windows_printer_name": "",
        "ip": "192.168.1.205",
        "port": 9100,
    },
    "pos_terminal": {
        "enabled": False,
        "mode": "simulation",  # simulation | tcp | serial
        "protocol": "json_pcpos",  # json_pcpos | behpardakht | saman | parsian | sadad
        "ip": "192.168.1.150",
        "port": 1362,
        "com_port": "COM3",
        "baudrate": 115200,
        "timeout_sec": 45,
    },
    "caller_id": {
        "enabled": False,
        "com_port": "COM4",
        "baudrate": 9600,
    },
}

ESC_INIT = b"\x1b\x40"
ESC_CUT = b"\x1d\x56\x41\x03"
ESC_DRAWER_KICK = b"\x1b\x70\x00\x19\xfa"

def load_config() -> dict[str, Any]:
    if not CONFIG_PATH.exists():
        save_config(DEFAULT_CONFIG)
        return json.loads(json.dumps(DEFAULT_CONFIG))
    try:
        loaded = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        loaded = {}
    merged = json.loads(json.dumps(DEFAULT_CONFIG))
    for k, v in loaded.items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            merged[k].update(v)
        else:
            merged[k] = v
    return merged

def save_config(cfg: dict[str, Any]) -> dict[str, Any]:
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return cfg

def get_local_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def list_system_printers() -> list[str]:
    """Enumerate installed printers on Windows (or CUPS on Linux/macOS)."""
    printers: list[str] = []
    if platform.system().lower() == "windows":
        try:
            import win32print  # type: ignore
            flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
            printers = [p[2] for p in win32print.EnumPrinters(flags)]
        except Exception:
            try:
                out = subprocess.check_output(
                    ["powershell", "-NoProfile", "-Command", "Get-Printer | Select-Object -ExpandProperty Name"],
                    stderr=subprocess.DEVNULL,
                    timeout=4,
                ).decode("utf-8", errors="ignore")
                printers = [line.strip() for line in out.splitlines() if line.strip()]
            except Exception:
                pass
    else:
        try:
            out = subprocess.check_output(["lpstat", "-a"], stderr=subprocess.DEVNULL, timeout=3).decode("utf-8", errors="ignore")
            printers = [line.split()[0] for line in out.splitlines() if line.strip()]
        except Exception:
            pass
    return printers

def list_serial_ports() -> list[str]:
    try:
        import serial.tools.list_ports  # type: ignore
        return [p.device for p in serial.tools.list_ports.comports()]
    except Exception:
        return []

def send_raw_tcp(ip: str, port: int, payload: bytes, timeout: float = 4.0) -> None:
    with socket.create_connection((ip, int(port)), timeout=timeout) as sock:
        sock.sendall(payload)

def send_raw_windows_printer(printer_name: str, payload: bytes, job_name: str = "HesabPro Job") -> None:
    try:
        import win32print  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "برای ارسال مستقیم RAW به پرینتر ویندوز، پکیج pywin32 لازم است (pip install pywin32) "
            "یا حالت چاپ را روی html_print یا network_escpos بگذارید."
        ) from exc
    h = win32print.OpenPrinter(printer_name)
    try:
        win32print.StartDocPrinter(h, 1, (job_name, None, "RAW"))
        try:
            win32print.StartPagePrinter(h)
            win32print.WritePrinter(h, payload)
            win32print.EndPagePrinter(h)
        finally:
            win32print.EndDocPrinter(h)
    finally:
        win32print.ClosePrinter(h)

def kick_cash_drawer() -> dict[str, Any]:
    cfg = load_config()["receipt_printer"]
    mode = cfg.get("mode", "html_print")
    if mode == "network_escpos":
        send_raw_tcp(cfg["ip"], int(cfg.get("port", 9100)), ESC_DRAWER_KICK)
        return {"ok": True, "message": "فرمان باز شدن کشوی پول به پرینتر شبکه ارسال شد."}
    if mode == "windows_raw" and cfg.get("windows_printer_name"):
        send_raw_windows_printer(cfg["windows_printer_name"], ESC_DRAWER_KICK, "CashDrawerKick")
        return {"ok": True, "message": "فرمان باز شدن کشوی پول به پرینتر ویندوز ارسال شد."}
    return {"ok": False, "message": "برای باز شدن خودکار کشوی پول، پرینتر حرارتی را روی حالت شبکه یا ویندوز RAW تنظیم کنید."}

def build_tspl_label(product_name: str, barcode: str, price_text: str, store_name: str = "",
                     width_mm: int = 50, height_mm: int = 30, copies: int = 1) -> bytes:
    """Build standard TSPL commands for TSC / Meva / Rongta / Xprinter barcode label printers."""
    safe_bc = "".join(c for c in str(barcode) if 32 <= ord(c) <= 126) or "000000"
    safe_price = "".join(c for c in str(price_text) if 32 <= ord(c) <= 126)
    # ASCII safe title fallback (Persian text on TSPL uses bitmap/HTML mode; ASCII prints directly)
    ascii_title = product_name.encode("ascii", errors="ignore").decode("ascii").strip() or "ITEM"
    cmds = [
        f"SIZE {width_mm} mm, {height_mm} mm",
        "GAP 2 mm, 0 mm",
        "DIRECTION 1",
        "CLS",
        f'TEXT 20,15,"2",0,1,1,"{ascii_title[:28]}"',
        f'BARCODE 20,55,"128",65,1,0,2,2,"{safe_bc}"',
        f'TEXT 20,155,"3",0,1,1,"{safe_price}"',
        f"PRINT {max(1, int(copies))},1",
        "",
    ]
    return "\r\n".join(cmds).encode("ascii", errors="ignore")

def build_zpl_label(product_name: str, barcode: str, price_text: str, copies: int = 1) -> bytes:
    """Build standard ZPL commands for Zebra label printers."""
    safe_bc = "".join(c for c in str(barcode) if 32 <= ord(c) <= 126) or "000000"
    ascii_title = product_name.encode("ascii", errors="ignore").decode("ascii").strip() or "ITEM"
    safe_price = "".join(c for c in str(price_text) if 32 <= ord(c) <= 126)
    zpl = (
        "^XA\n"
        f"^FO30,20^A0N,26,26^FD{ascii_title[:30]}^FS\n"
        f"^FO30,60^BY2^BCN,70,Y,N,N^FD{safe_bc}^FS\n"
        f"^FO30,165^A0N,28,28^FD{safe_price}^FS\n"
        f"^PQ{max(1, int(copies))}\n"
        "^XZ\n"
    )
    return zpl.encode("ascii", errors="ignore")

def print_raw_label(product_name: str, barcode: str, price_text: str, copies: int = 1) -> dict[str, Any]:
    cfg = load_config()["label_printer"]
    mode = cfg.get("mode", "html_svg")
    if mode == "html_svg":
        return {"ok": True, "mode": "html_svg", "message": "آماده چاپ از طریق پیش‌نمایش دقیق لیبل فارسی"}
    if mode == "tspl_network":
        payload = build_tspl_label(product_name, barcode, price_text, width_mm=cfg.get("width_mm", 50), height_mm=cfg.get("height_mm", 30), copies=copies)
        send_raw_tcp(cfg["ip"], int(cfg.get("port", 9100)), payload)
        return {"ok": True, "mode": mode, "message": "دستور چاپ TSPL به لیبل‌زن شبکه ارسال شد."}
    if mode == "tspl_windows":
        payload = build_tspl_label(product_name, barcode, price_text, width_mm=cfg.get("width_mm", 50), height_mm=cfg.get("height_mm", 30), copies=copies)
        send_raw_windows_printer(cfg["windows_printer_name"], payload, "HesabPro Label")
        return {"ok": True, "mode": mode, "message": "دستور چاپ TSPL به لیبل‌زن ویندوز ارسال شد."}
    if mode == "zpl_network":
        payload = build_zpl_label(product_name, barcode, price_text, copies=copies)
        send_raw_tcp(cfg["ip"], int(cfg.get("port", 9100)), payload)
        return {"ok": True, "mode": mode, "message": "دستور چاپ ZPL به لیبل‌زن Zebra ارسال شد."}
    return {"ok": False, "message": "حالت لیبل‌زن نامعتبر است."}

def send_amount_to_pos(amount_rial: int, invoice_no: str = "") -> dict[str, Any]:
    """Send transaction amount (in Rial) to Bank POS Terminal via LAN TCP, Serial COM or Simulation."""
    cfg = load_config()["pos_terminal"]
    if not cfg.get("enabled") and cfg.get("mode") != "simulation":
        return {"ok": False, "message": "اتصال مستقیم کارتخوان در تنظیمات سخت‌افزار فعال نیست."}
    mode = cfg.get("mode", "simulation")
    protocol = cfg.get("protocol", "json_pcpos")

    if mode == "simulation":
        return {
            "ok": True,
            "simulated": True,
            "rrn": f"SIM{str(amount_rial)[-4:]}9921",
            "amount_rial": int(amount_rial),
            "message": f"مبلغ {amount_rial:,} ریال در حالت آزمایشی روی کارتخوان تایید شد.",
        }

    # Build protocol packet
    if protocol == "json_pcpos":
        packet = json.dumps({"Amount": str(int(amount_rial)), "OrderId": invoice_no, "Action": "Sale"}).encode("utf-8")
    elif protocol == "behpardakht":
        packet = f"AM={int(amount_rial)};OR={invoice_no};\r\n".encode("ascii")
    elif protocol == "saman":
        packet = f"0000{int(amount_rial)}|{invoice_no}\n".encode("ascii")
    else:
        packet = f"SALE|{int(amount_rial)}|{invoice_no}\r\n".encode("ascii")

    timeout = float(cfg.get("timeout_sec", 45))
    if mode == "tcp":
        with socket.create_connection((cfg["ip"], int(cfg.get("port", 1362))), timeout=timeout) as sock:
            sock.settimeout(timeout)
            sock.sendall(packet)
            resp = sock.recv(2048).decode("utf-8", errors="ignore").strip()
        return {"ok": True, "raw_response": resp, "message": "مبلغ به کارتخوان ارسال شد.", "amount_rial": int(amount_rial)}

    if mode == "serial":
        try:
            import serial  # type: ignore
        except ImportError as exc:
            raise RuntimeError("برای اتصال کارتخوان با پورت COM، پکیج pyserial را نصب کنید: pip install pyserial") from exc
        with serial.Serial(cfg["com_port"], int(cfg.get("baudrate", 115200)), timeout=timeout) as ser:
            ser.write(packet)
            resp = ser.read(512).decode("utf-8", errors="ignore").strip()
        return {"ok": True, "raw_response": resp, "message": "مبلغ از طریق پورت سریال به کارتخوان ارسال شد.", "amount_rial": int(amount_rial)}

    return {"ok": False, "message": "حالت کارتخوان پشتیبانی نمی‌شود."}

def parse_weighted_barcode(barcode: str, prefixes_csv: str = "20,21,22,27,28,29", mode: str = "weight_grams") -> dict[str, Any] | None:
    """Parse standard 13-digit supermarket scale barcodes: PP + 5-digit PLU + 5-digit value + check."""
    bc = "".join(c for c in str(barcode).strip() if c.isdigit())
    if len(bc) != 13:
        return None
    prefixes = [p.strip() for p in prefixes_csv.split(",") if p.strip()]
    prefix = bc[:2]
    if prefix not in prefixes:
        return None
    plu = bc[2:7]
    raw_val = int(bc[7:12])
    if mode == "price":
        return {"plu": plu, "mode": "price", "total_price_rial": raw_val * 10, "qty": 1.0}
    return {"plu": plu, "mode": "weight_grams", "qty": round(raw_val / 1000.0, 3)}
