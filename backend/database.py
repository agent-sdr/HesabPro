"""SQLite WAL-mode universal multi-industry database layer for HesabPro v3.0 (Clean Production Edition)."""
from __future__ import annotations
import hashlib
import hmac
import json
import secrets
import shutil
import sqlite3
import zipfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from .shamsi import normalize_persian, today_shamsi_int, utc_now_iso

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DB_PATH = DATA_DIR / "store.db"
BACKUP_DIR = DATA_DIR / "backups"

DEFAULT_SETTINGS: dict[str, str] = {
    "store_name": "کسب‌وکار من",
    "store_phone": "",
    "store_address": "",
    "store_instagram": "",
    "store_national_id": "",
    "receipt_footer": "از خرید و اعتماد شما سپاسگزاریم",
    "business_type": "",
    "onboarding_done": "0",
    "currency_display": "toman",
    "tax_rate": "0",
    "service_fee_rate": "0",
    "packaging_fee": "0",
    "weighted_barcode_prefix": "20,21,22,27,28,29",
    "weighted_barcode_mode": "weight_grams",
    "theme": "ivory",           # ivory | midnight | emerald | obsidian
    "font_scale": "normal",     # compact | normal | large
    "pos_layout": "keyboard",   # keyboard | touch
    "default_print_format": "thermal",
    # Modular Feature Flags
    "enable_variants": "0",
    "enable_serials": "0",
    "enable_multi_unit": "0",
    "enable_expiry": "0",
    "enable_weighted_barcode": "0",
    "enable_recipes": "0",
    "enable_tables": "0",
    "enable_kitchen_print": "0",
    "enable_cheques": "1",
    "enable_installments": "1",
    "enable_loyalty": "1",
    "enable_wholesale_tiers": "0",
    "enable_logistics": "0",
    "enable_production": "0",
    "enable_specs": "0",
    "enable_a4_invoice": "1",
    "enable_proforma": "1",
}

BUSINESS_PROFILES: dict[str, dict[str, Any]] = {
    "shop": {
        "title": "شاپ، پوشاک و خرده‌فروشی",
        "icon": "bag",
        "desc": "پوشاک، کفش، لوازم خانگی و آرایشی (متغیر رنگ و سایز، بارکد، اقساط، باشگاه مشتریان)",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "thermal",
            "enable_variants": "1", "enable_serials": "0", "enable_multi_unit": "0",
            "enable_expiry": "0", "enable_weighted_barcode": "0", "enable_recipes": "0",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "1", "enable_loyalty": "1", "enable_wholesale_tiers": "0",
            "enable_logistics": "0", "enable_production": "0", "enable_specs": "0",
            "enable_a4_invoice": "1", "enable_proforma": "1",
        },
    },
    "auto_parts": {
        "title": "قطعات خودرو، یدکی و اسپرت",
        "icon": "car",
        "desc": "کد فنی OEM، سازگاری خودرو، قیمت همکاری و مکانیکی، گارانتی، پیش‌فاکتور و اقساط",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "thermal",
            "enable_variants": "1", "enable_serials": "1", "enable_multi_unit": "1",
            "enable_expiry": "0", "enable_weighted_barcode": "0", "enable_recipes": "0",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "1", "enable_loyalty": "1", "enable_wholesale_tiers": "1",
            "enable_logistics": "1", "enable_production": "0", "enable_specs": "1",
            "enable_a4_invoice": "1", "enable_proforma": "1",
        },
    },
    "digital": {
        "title": "محصولات دیجیتال، موبایل و کامپیوتر",
        "icon": "cpu",
        "desc": "ثبت دقیق سریال و IMEI، گارانتی، متغیر حافظه و رنگ، اقساط، پیش‌فاکتور و چاپ رسمی A4",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "a4",
            "enable_variants": "1", "enable_serials": "1", "enable_multi_unit": "0",
            "enable_expiry": "0", "enable_weighted_barcode": "0", "enable_recipes": "0",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "1", "enable_loyalty": "1", "enable_wholesale_tiers": "1",
            "enable_logistics": "0", "enable_production": "0", "enable_specs": "1",
            "enable_a4_invoice": "1", "enable_proforma": "1",
        },
    },
    "cement_materials": {
        "title": "سیمان‌فروشی، مصالح ساختمانی و شرکتی",
        "icon": "layers",
        "desc": "فروش کیسه‌ای و تنی، انتخاب ماشین حمل، کرایه حمل، باسکول، پروژه و قرارداد، چک و بارنامه A4",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "a4",
            "enable_variants": "0", "enable_serials": "0", "enable_multi_unit": "1",
            "enable_expiry": "0", "enable_weighted_barcode": "0", "enable_recipes": "0",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "1", "enable_loyalty": "0", "enable_wholesale_tiers": "1",
            "enable_logistics": "1", "enable_production": "0", "enable_specs": "1",
            "enable_a4_invoice": "1", "enable_proforma": "1",
        },
    },
    "wholesale": {
        "title": "فروش عمده، بنکداری و پخش مویرگی",
        "icon": "box",
        "desc": "قیمت ۳ سطحی (خرده/عمده/شرکتی)، کارتن و پالت، حداقل سفارش، بارنامه راننده و چک صیادی",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "a4",
            "enable_variants": "0", "enable_serials": "0", "enable_multi_unit": "1",
            "enable_expiry": "1", "enable_weighted_barcode": "0", "enable_recipes": "0",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "1", "enable_loyalty": "0", "enable_wholesale_tiers": "1",
            "enable_logistics": "1", "enable_production": "0", "enable_specs": "0",
            "enable_a4_invoice": "1", "enable_proforma": "1",
        },
    },
    "petroleum_agri": {
        "title": "فرآورده‌های نفتی، روغن موتور و کشاورزی",
        "icon": "droplet",
        "desc": "فروش لیتر، بشکه، کیسه و تن، گرید و ویسکوزیته، انقضای سم و کود، تانکر و نسیه فصلی",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "a4",
            "enable_variants": "0", "enable_serials": "0", "enable_multi_unit": "1",
            "enable_expiry": "1", "enable_weighted_barcode": "0", "enable_recipes": "0",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "1", "enable_loyalty": "0", "enable_wholesale_tiers": "1",
            "enable_logistics": "1", "enable_production": "0", "enable_specs": "1",
            "enable_a4_invoice": "1", "enable_proforma": "1",
        },
    },
    "restaurant": {
        "title": "رستوران، فست‌فود و کافه",
        "icon": "utensils",
        "desc": "نقشه سالن و میزها، رسپی و کسر خودکار مواد اولیه، چاپ آشپزخانه و بار، بیرون‌بر و پیک",
        "flags": {
            "pos_layout": "touch", "default_print_format": "thermal",
            "enable_variants": "0", "enable_serials": "0", "enable_multi_unit": "0",
            "enable_expiry": "1", "enable_weighted_barcode": "0", "enable_recipes": "1",
            "enable_tables": "1", "enable_kitchen_print": "1", "enable_cheques": "1",
            "enable_installments": "0", "enable_loyalty": "1", "enable_wholesale_tiers": "0",
            "enable_logistics": "0", "enable_production": "0", "enable_specs": "0",
            "enable_a4_invoice": "0", "enable_proforma": "0",
        },
    },
    "icecream_juice": {
        "title": "بستنی‌فروشی، آبمیوه و قنادی",
        "icon": "sparkles",
        "desc": "صندوق لمسی سریع، فروش کیلویی و اسکوپی، بارکد ترازو، رسپی و تولید کارگاهی",
        "flags": {
            "pos_layout": "touch", "default_print_format": "thermal",
            "enable_variants": "1", "enable_serials": "0", "enable_multi_unit": "0",
            "enable_expiry": "1", "enable_weighted_barcode": "1", "enable_recipes": "1",
            "enable_tables": "0", "enable_kitchen_print": "1", "enable_cheques": "1",
            "enable_installments": "0", "enable_loyalty": "1", "enable_wholesale_tiers": "0",
            "enable_logistics": "0", "enable_production": "1", "enable_specs": "0",
            "enable_a4_invoice": "0", "enable_proforma": "0",
        },
    },
    "protein_butcher": {
        "title": "سوپر پروتئینی، قصابی و میوه‌فروشی",
        "icon": "scale",
        "desc": "بارکد وزنی ۱۳ رقمی ترازو (گرم/کیلو)، ثبت دقیق ضایعات و استخوان، انقضای کوتاه FIFO",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "thermal",
            "enable_variants": "0", "enable_serials": "0", "enable_multi_unit": "1",
            "enable_expiry": "1", "enable_weighted_barcode": "1", "enable_recipes": "0",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "0", "enable_loyalty": "1", "enable_wholesale_tiers": "1",
            "enable_logistics": "0", "enable_production": "0", "enable_specs": "0",
            "enable_a4_invoice": "0", "enable_proforma": "0",
        },
    },
    "hypermarket": {
        "title": "هایپرمارکت و سوپرمارکت",
        "icon": "cart",
        "desc": "اسکن سریع کیبوردی، بارکد ترازو، انقضا، فروش کارتن و عدد، معلق کردن فاکتور و شیفت",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "thermal",
            "enable_variants": "0", "enable_serials": "0", "enable_multi_unit": "1",
            "enable_expiry": "1", "enable_weighted_barcode": "1", "enable_recipes": "0",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "0", "enable_loyalty": "1", "enable_wholesale_tiers": "0",
            "enable_logistics": "0", "enable_production": "0", "enable_specs": "0",
            "enable_a4_invoice": "0", "enable_proforma": "0",
        },
    },
    "factory": {
        "title": "کارخانه، تولیدی و کارگاه صنعتی",
        "icon": "factory",
        "desc": "خط تولید و دستور تولید (BOM + دستمزد و سربار)، فروش شرکتی، باسکول، پیش‌فاکتور و چک",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "a4",
            "enable_variants": "1", "enable_serials": "1", "enable_multi_unit": "1",
            "enable_expiry": "1", "enable_weighted_barcode": "0", "enable_recipes": "1",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "1", "enable_loyalty": "0", "enable_wholesale_tiers": "1",
            "enable_logistics": "1", "enable_production": "1", "enable_specs": "1",
            "enable_a4_invoice": "1", "enable_proforma": "1",
        },
    },
    "services_workshop": {
        "title": "تعمیرگاه، خدمات فنی، کلینیک و پیمانکاری",
        "icon": "wrench",
        "desc": "ترکیب اجرت خدمات و قطعات مصرفی، پرونده دستگاه یا خودرو، گارانتی، پیش‌فاکتور و اقساط",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "a4",
            "enable_variants": "0", "enable_serials": "1", "enable_multi_unit": "0",
            "enable_expiry": "0", "enable_weighted_barcode": "0", "enable_recipes": "0",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "1", "enable_loyalty": "1", "enable_wholesale_tiers": "0",
            "enable_logistics": "1", "enable_production": "0", "enable_specs": "1",
            "enable_a4_invoice": "1", "enable_proforma": "1",
        },
    },
    "custom": {
        "title": "سایر مشاغل و کسب‌وکار ترکیبی (آزاد)",
        "icon": "sliders",
        "desc": "فعال‌سازی آزادانه ماژول‌های دلخواه برای هر نوع کسب‌وکار فروشگاهی، خدماتی یا صنعتی",
        "flags": {
            "pos_layout": "keyboard", "default_print_format": "thermal",
            "enable_variants": "1", "enable_serials": "1", "enable_multi_unit": "1",
            "enable_expiry": "1", "enable_weighted_barcode": "1", "enable_recipes": "1",
            "enable_tables": "0", "enable_kitchen_print": "0", "enable_cheques": "1",
            "enable_installments": "1", "enable_loyalty": "1", "enable_wholesale_tiers": "1",
            "enable_logistics": "1", "enable_production": "1", "enable_specs": "1",
            "enable_a4_invoice": "1", "enable_proforma": "1",
        },
    },
}

SCHEMA_SQL = r"""
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'cashier',
    permissions_json TEXT NOT NULL DEFAULT '{}',
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id INTEGER,
    summary TEXT,
    old_value_json TEXT,
    new_value_json TEXT,
    shamsi_date INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    color TEXT DEFAULT '#4f46e5',
    sort_order INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    name TEXT NOT NULL,
    search_normalized TEXT NOT NULL,
    barcode TEXT UNIQUE,
    sku TEXT,
    part_number TEXT DEFAULT '',
    compatibility_spec TEXT DEFAULT '',
    product_type TEXT NOT NULL DEFAULT 'goods',
    base_unit TEXT NOT NULL DEFAULT 'عدد',
    last_buy_price INTEGER NOT NULL DEFAULT 0,
    avg_buy_price INTEGER NOT NULL DEFAULT 0,
    sell_price INTEGER NOT NULL DEFAULT 0,
    wholesale_price INTEGER NOT NULL DEFAULT 0,
    vip_price INTEGER NOT NULL DEFAULT 0,
    stock_qty REAL NOT NULL DEFAULT 0,
    min_stock_alert REAL NOT NULL DEFAULT 5,
    min_order_qty REAL NOT NULL DEFAULT 0,
    max_order_qty REAL NOT NULL DEFAULT 0,
    is_quick_item INTEGER NOT NULL DEFAULT 0,
    kitchen_printer_group TEXT DEFAULT 'kitchen',
    warranty_months INTEGER NOT NULL DEFAULT 0,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_products_search ON products(search_normalized);
CREATE INDEX IF NOT EXISTS idx_products_barcode ON products(barcode);

CREATE TABLE IF NOT EXISTS product_variants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    variant_name TEXT NOT NULL,
    barcode TEXT UNIQUE,
    sell_price_override INTEGER,
    stock_qty REAL NOT NULL DEFAULT 0,
    is_active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS product_units (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    unit_name TEXT NOT NULL,
    conversion_factor REAL NOT NULL DEFAULT 1,
    barcode TEXT UNIQUE,
    sell_price INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS inventory_batches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    variant_id INTEGER REFERENCES product_variants(id) ON DELETE SET NULL,
    batch_or_serial TEXT,
    expiry_date_shamsi INTEGER,
    buy_price INTEGER NOT NULL DEFAULT 0,
    qty_initial REAL NOT NULL DEFAULT 0,
    qty_remaining REAL NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS recipes_bom (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    finished_product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    ingredient_product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    qty_required REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS production_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_no TEXT UNIQUE NOT NULL,
    finished_product_id INTEGER NOT NULL REFERENCES products(id),
    finished_product_name TEXT NOT NULL,
    qty_produced REAL NOT NULL,
    raw_material_cost INTEGER NOT NULL DEFAULT 0,
    overhead_cost INTEGER NOT NULL DEFAULT 0,
    total_unit_cost INTEGER NOT NULL DEFAULT 0,
    user_id INTEGER REFERENCES users(id),
    shamsi_date INTEGER NOT NULL,
    notes TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'completed',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS restaurant_tables (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hall_name TEXT NOT NULL DEFAULT 'سالن اصلی',
    table_number TEXT NOT NULL,
    capacity INTEGER NOT NULL DEFAULT 4,
    status TEXT NOT NULL DEFAULT 'free',
    current_invoice_id INTEGER
);

CREATE TABLE IF NOT EXISTS parties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL DEFAULT 'customer',
    name TEXT NOT NULL,
    search_normalized TEXT NOT NULL,
    phone TEXT,
    address TEXT,
    subscription_code TEXT,
    credit_limit INTEGER NOT NULL DEFAULT 0,
    balance INTEGER NOT NULL DEFAULT 0,
    loyalty_points INTEGER NOT NULL DEFAULT 0,
    notes TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_parties_phone ON parties(phone);
CREATE INDEX IF NOT EXISTS idx_parties_search ON parties(search_normalized);

CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    type TEXT NOT NULL DEFAULT 'cash',
    current_balance INTEGER NOT NULL DEFAULT 0,
    is_default INTEGER NOT NULL DEFAULT 0,
    is_active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS shifts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    username TEXT,
    opened_at TEXT NOT NULL,
    closed_at TEXT,
    shamsi_date INTEGER NOT NULL,
    opening_cash INTEGER NOT NULL DEFAULT 0,
    expected_cash INTEGER NOT NULL DEFAULT 0,
    actual_cash INTEGER,
    pos_total INTEGER NOT NULL DEFAULT 0,
    discrepancy INTEGER NOT NULL DEFAULT 0,
    notes TEXT,
    status TEXT NOT NULL DEFAULT 'open'
);

CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no TEXT UNIQUE NOT NULL,
    type TEXT NOT NULL DEFAULT 'sale',
    status TEXT NOT NULL DEFAULT 'finalized', -- finalized | draft_hold | open_table | proforma | void
    party_id INTEGER REFERENCES parties(id) ON DELETE SET NULL,
    shift_id INTEGER REFERENCES shifts(id) ON DELETE SET NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    table_id INTEGER REFERENCES restaurant_tables(id) ON DELETE SET NULL,
    order_channel TEXT NOT NULL DEFAULT 'in_store',
    courier_id INTEGER REFERENCES parties(id) ON DELETE SET NULL,
    price_tier TEXT NOT NULL DEFAULT 'retail',
    vehicle_type TEXT DEFAULT '',
    driver_name TEXT DEFAULT '',
    vehicle_plate TEXT DEFAULT '',
    freight_cost INTEGER NOT NULL DEFAULT 0,
    weighbridge_weight REAL NOT NULL DEFAULT 0,
    project_or_contract TEXT DEFAULT '',
    subtotal INTEGER NOT NULL DEFAULT 0,
    discount_amount INTEGER NOT NULL DEFAULT 0,
    tax_amount INTEGER NOT NULL DEFAULT 0,
    service_or_packaging_fee INTEGER NOT NULL DEFAULT 0,
    total_amount INTEGER NOT NULL DEFAULT 0,
    paid_amount INTEGER NOT NULL DEFAULT 0,
    profit_amount INTEGER NOT NULL DEFAULT 0,
    payment_summary TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    shamsi_date INTEGER NOT NULL,
    hour_of_day INTEGER NOT NULL DEFAULT 12,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_invoices_date ON invoices(shamsi_date);
CREATE INDEX IF NOT EXISTS idx_invoices_type_status ON invoices(type, status);

CREATE TABLE IF NOT EXISTS invoice_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    product_name TEXT NOT NULL,
    variant_id INTEGER REFERENCES product_variants(id) ON DELETE SET NULL,
    variant_name TEXT DEFAULT '',
    unit_id INTEGER REFERENCES product_units(id) ON DELETE SET NULL,
    unit_name TEXT DEFAULT 'عدد',
    conversion_factor REAL NOT NULL DEFAULT 1,
    serial_number TEXT DEFAULT '',
    qty REAL NOT NULL,
    unit_price INTEGER NOT NULL,
    cost_price_snapshot INTEGER NOT NULL DEFAULT 0,
    discount_amount INTEGER NOT NULL DEFAULT 0,
    line_total INTEGER NOT NULL,
    item_note TEXT DEFAULT '',
    kitchen_printer_group TEXT DEFAULT 'kitchen',
    kitchen_printed INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER REFERENCES accounts(id),
    party_id INTEGER REFERENCES parties(id) ON DELETE SET NULL,
    invoice_id INTEGER REFERENCES invoices(id) ON DELETE SET NULL,
    shift_id INTEGER REFERENCES shifts(id) ON DELETE SET NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    category TEXT NOT NULL DEFAULT 'فروش',
    direction TEXT NOT NULL,
    amount INTEGER NOT NULL,
    method TEXT NOT NULL DEFAULT 'cash',
    shamsi_date INTEGER NOT NULL,
    note TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_tx_date ON transactions(shamsi_date);

CREATE TABLE IF NOT EXISTS cheques (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    party_id INTEGER REFERENCES parties(id) ON DELETE SET NULL,
    invoice_id INTEGER REFERENCES invoices(id) ON DELETE SET NULL,
    direction TEXT NOT NULL DEFAULT 'received',
    sayadi_id TEXT DEFAULT '',
    bank_name TEXT NOT NULL,
    cheque_number TEXT DEFAULT '',
    amount INTEGER NOT NULL,
    due_date_shamsi INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    note TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS installments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER REFERENCES invoices(id) ON DELETE SET NULL,
    party_id INTEGER NOT NULL REFERENCES parties(id) ON DELETE CASCADE,
    installment_no INTEGER NOT NULL,
    due_date_shamsi INTEGER NOT NULL,
    amount INTEGER NOT NULL,
    late_fee INTEGER NOT NULL DEFAULT 0,
    paid_amount INTEGER NOT NULL DEFAULT 0,
    paid_date_shamsi INTEGER,
    status TEXT NOT NULL DEFAULT 'pending',
    note TEXT DEFAULT ''
);
"""

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120000)
    return f"pbkdf2${salt}${dk.hex()}"

def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, salt, hex_digest = stored_hash.split("$")
        if scheme != "pbkdf2":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120000)
        return hmac.compare_digest(dk.hex(), hex_digest)
    except Exception:
        return False

def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=30.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

@contextmanager
def db_session(db_path: Path | None = None):
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def _ensure_column(conn: sqlite3.Connection, table: str, col: str, definition: str) -> None:
    cols = {r["name"] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if col not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {definition}")

def init_db(db_path: Path | None = None) -> None:
    with db_session(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        for col, defn in [
            ("part_number", "TEXT DEFAULT ''"),
            ("compatibility_spec", "TEXT DEFAULT ''"),
            ("wholesale_price", "INTEGER NOT NULL DEFAULT 0"),
            ("vip_price", "INTEGER NOT NULL DEFAULT 0"),
            ("min_order_qty", "REAL NOT NULL DEFAULT 0"),
            ("max_order_qty", "REAL NOT NULL DEFAULT 0"),
        ]:
            _ensure_column(conn, "products", col, defn)
        for col, defn in [
            ("price_tier", "TEXT NOT NULL DEFAULT 'retail'"),
            ("vehicle_type", "TEXT DEFAULT ''"),
            ("driver_name", "TEXT DEFAULT ''"),
            ("vehicle_plate", "TEXT DEFAULT ''"),
            ("freight_cost", "INTEGER NOT NULL DEFAULT 0"),
            ("weighbridge_weight", "REAL NOT NULL DEFAULT 0"),
            ("project_or_contract", "TEXT DEFAULT ''"),
        ]:
            _ensure_column(conn, "invoices", col, defn)

        for k, v in DEFAULT_SETTINGS.items():
            conn.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))

        # Upgrade legacy theme value 'light'/'dark' cleanly
        cur_theme = conn.execute("SELECT value FROM settings WHERE key='theme'").fetchone()
        if cur_theme and cur_theme["value"] in ("light", "dark"):
            mapped = "ivory" if cur_theme["value"] == "light" else "midnight"
            conn.execute("UPDATE settings SET value=? WHERE key='theme'", (mapped,))

        for name, typ, is_def in [
            ("صندوق نقدی اصلی", "cash", 1),
            ("دستگاه کارتخوان (POS)", "pos", 0),
            ("حساب بانکی اصلی", "bank", 0),
        ]:
            conn.execute(
                "INSERT OR IGNORE INTO accounts (name, type, is_default) VALUES (?, ?, ?)",
                (name, typ, is_def),
            )

        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            admin_perms = {
                "can_see_profit": True, "can_see_buy_price": True, "can_void_invoice": True,
                "can_edit_prices": True, "can_manage_users": True, "can_view_reports": True, "can_backup": True,
            }
            cashier_perms = {
                "can_see_profit": False, "can_see_buy_price": False, "can_void_invoice": False,
                "can_edit_prices": False, "can_manage_users": False, "can_view_reports": False, "can_backup": False,
            }
            conn.execute(
                "INSERT INTO users (username, full_name, password_hash, role, permissions_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                ("admin", "مدیر سیستم", hash_password("1234"), "admin", json.dumps(admin_perms), utc_now_iso()),
            )
            conn.execute(
                "INSERT INTO users (username, full_name, password_hash, role, permissions_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                ("cashier", "صندوقدار شیفت", hash_password("1234"), "cashier", json.dumps(cashier_perms), utc_now_iso()),
            )

        # Essential walk-in cash customer only (zero fake sample items or fake people)
        if conn.execute("SELECT COUNT(*) FROM parties").fetchone()[0] == 0:
            conn.execute(
                "INSERT INTO parties (type, name, search_normalized, phone, created_at) VALUES ('customer', 'مشتری گذری (نقدی)', ?, '', ?)",
                (normalize_persian("مشتری گذری نقدی"), utc_now_iso()),
            )

def log_audit(
    conn: sqlite3.Connection,
    user: dict[str, Any] | None,
    action: str,
    entity_type: str,
    entity_id: int | None = None,
    summary: str = "",
    old_val: Any = None,
    new_val: Any = None,
) -> None:
    conn.execute(
        """INSERT INTO audit_logs
           (user_id, username, action, entity_type, entity_id, summary, old_value_json, new_value_json, shamsi_date, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user["id"] if user else None,
            user["username"] if user else "system",
            action, entity_type, entity_id, summary,
            json.dumps(old_val, ensure_ascii=False) if old_val is not None else None,
            json.dumps(new_val, ensure_ascii=False) if new_val is not None else None,
            today_shamsi_int(), utc_now_iso(),
        ),
    )

def apply_profile_preset(conn: sqlite3.Connection, business_type: str, store_name: str = "") -> None:
    prof = BUSINESS_PROFILES.get(business_type, BUSINESS_PROFILES["shop"])
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('business_type', ?)", (business_type,))
    for k, v in prof["flags"].items():
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (k, str(v)))
    if store_name.strip():
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('store_name', ?)", (store_name.strip(),))
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('onboarding_done', '1')")

def create_safe_backup(db_path: Path | None = None, prefix: str = "backup") -> Path:
    src = db_path or DB_PATH
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    ts = f"{today_shamsi_int()}_{utc_now_iso().replace(':', '-').replace('+', '_')}"
    raw_snap = BACKUP_DIR / f"{prefix}_{ts}.db"
    zip_out = BACKUP_DIR / f"{prefix}_{ts}.db.zip"
    with get_connection(src) as conn:
        escaped = str(raw_snap).replace("'", "''")
        conn.execute(f"VACUUM INTO '{escaped}'")
    with zipfile.ZipFile(zip_out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(raw_snap, arcname="store.db")
    raw_snap.unlink(missing_ok=True)
    backups = sorted(BACKUP_DIR.glob("*.db.zip"), key=lambda p: p.stat().st_mtime, reverse=True)
    for old in backups[30:]:
        old.unlink(missing_ok=True)
    return zip_out

def restore_backup_zip(zip_bytes: bytes, db_path: Path | None = None) -> None:
    dst = db_path or DB_PATH
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        create_safe_backup(dst, prefix="pre_restore")
    temp_db = BACKUP_DIR / "restore_candidate.db"
    if zip_bytes[:4] == b"PK\x03\x04":
        temp_zip = BACKUP_DIR / "restore_candidate.zip"
        temp_zip.write_bytes(zip_bytes)
        with zipfile.ZipFile(temp_zip, "r") as zf:
            names = [n for n in zf.namelist() if n.endswith(".db")]
            if not names:
                temp_zip.unlink(missing_ok=True)
                raise ValueError("فایل دیتابیس (.db) داخل فایل زیپ یافت نشد.")
            temp_db.write_bytes(zf.read(names[0]))
        temp_zip.unlink(missing_ok=True)
    else:
        temp_db.write_bytes(zip_bytes)
    chk = sqlite3.connect(str(temp_db))
    try:
        res = chk.execute("PRAGMA integrity_check;").fetchone()[0]
        if res != "ok":
            raise ValueError("فایل بکاپ خراب یا نامعتبر است.")
    finally:
        chk.close()
    for suffix in ("-wal", "-shm"):
        p = Path(str(dst) + suffix)
        if p.exists():
            p.unlink()
    shutil.move(str(temp_db), str(dst))
