"""HesabPro v3.0 FastAPI Backend — Modern Universal Accounting, POS, P&L, Stocktaking & Logistics."""
from __future__ import annotations
import datetime
import hashlib
import hmac
import json
import secrets
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, File, HTTPException, Header, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

from . import database as db
from . import excel_io
from . import hardware
from . import license_manager
from .shamsi import (
    add_days_shamsi,
    format_shamsi_int,
    normalize_persian,
    parse_shamsi_to_int,
    today_shamsi_int,
    today_shamsi_str,
    utc_now_iso,
)

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
SESSION_SECRET = secrets.token_hex(32)
ACTIVE_TOKENS: dict[str, int] = {}

app = FastAPI(title="HesabPro Modern Accounting Suite v3.0", version="3.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for sub in ("css", "js", "fonts"):
    sub_dir = FRONTEND_DIR / sub
    sub_dir.mkdir(parents=True, exist_ok=True)
    app.mount(f"/{sub}", StaticFiles(directory=str(sub_dir)), name=sub)

@app.on_event("startup")
def _startup() -> None:
    db.init_db()
    hardware.load_config()

# ---------------------------------------------------------------------------
# Auth & Guard Helpers
# ---------------------------------------------------------------------------
def _issue_token(user_id: int) -> str:
    raw = f"{user_id}:{secrets.token_hex(16)}"
    sig = hmac.new(SESSION_SECRET.encode(), raw.encode(), hashlib.sha256).hexdigest()[:24]
    tok = f"{raw}.{sig}"
    ACTIVE_TOKENS[tok] = user_id
    return tok

def _row_to_user(row: Any) -> dict[str, Any]:
    try:
        perms = json.loads(row["permissions_json"] or "{}")
    except Exception:
        perms = {}
    return {
        "id": row["id"],
        "username": row["username"],
        "full_name": row["full_name"],
        "role": row["role"],
        "permissions": perms,
        "is_active": bool(row["is_active"]),
    }

def get_current_user(x_auth_token: str | None = Header(default=None)) -> dict[str, Any]:
    with db.db_session() as conn:
        if x_auth_token and x_auth_token in ACTIVE_TOKENS:
            uid = ACTIVE_TOKENS[x_auth_token]
            row = conn.execute("SELECT * FROM users WHERE id = ? AND is_active = 1", (uid,)).fetchone()
            if row:
                return _row_to_user(row)
        if x_auth_token:
            raise HTTPException(status_code=401, detail="نشست کاربری منقضی شده است؛ لطفاً دوباره وارد شوید.")
        row = conn.execute("SELECT * FROM users WHERE role = 'admin' AND is_active = 1 ORDER BY id LIMIT 1").fetchone()
        if not row:
            raise HTTPException(status_code=401, detail="کاربر فعالی یافت نشد.")
        return _row_to_user(row)

def require_write_license() -> dict[str, Any]:
    lic = license_manager.get_license_status()
    if not lic.get("can_write"):
        raise HTTPException(
            status_code=403,
            detail=lic.get("message", "برنامه در حالت فقط‌خواندنی است. لطفاً لایسنس معتبر وارد کنید."),
        )
    return lic

def _get_settings_dict(conn: Any) -> dict[str, str]:
    return {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM settings").fetchall()}

@app.get("/", response_class=HTMLResponse)
def serve_index() -> HTMLResponse:
    idx = FRONTEND_DIR / "index.html"
    if not idx.exists():
        return HTMLResponse("<h1>HesabPro frontend not found</h1>", status_code=404)
    return HTMLResponse(idx.read_text(encoding="utf-8"))

# ---------------------------------------------------------------------------
# Auth, Bootstrap & Global Search (Command Palette Ctrl+K)
# ---------------------------------------------------------------------------
@app.post("/api/auth/login")
async def login(request: Request) -> dict[str, Any]:
    body = await request.json()
    username = str(body.get("username", "")).strip()
    password = str(body.get("password", ""))
    with db.db_session() as conn:
        row = conn.execute("SELECT * FROM users WHERE username = ? AND is_active = 1", (username,)).fetchone()
        if not row or not db.verify_password(password, row["password_hash"]):
            raise HTTPException(status_code=401, detail="نام کاربری یا رمز عبور اشتباه است.")
        user = _row_to_user(row)
        token = _issue_token(user["id"])
        db.log_audit(conn, user, "login", "user", user["id"], f"ورود کاربر {user['full_name']}")
    return {"token": token, "user": user}

@app.get("/api/bootstrap")
def bootstrap(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with db.db_session() as conn:
        settings = _get_settings_dict(conn)
        accounts = [dict(r) for r in conn.execute("SELECT * FROM accounts WHERE is_active = 1 ORDER BY is_default DESC, id").fetchall()]
        categories = [dict(r) for r in conn.execute("SELECT * FROM categories ORDER BY sort_order, name").fetchall()]
        open_shift = conn.execute("SELECT * FROM shifts WHERE status = 'open' ORDER BY id DESC LIMIT 1").fetchone()
    cfg = hardware.load_config()
    lan_ip = hardware.get_local_lan_ip()
    port = cfg.get("server_port", 8765)
    profiles_meta = [
        {"key": k, "title": v["title"], "icon": v["icon"], "desc": v["desc"]}
        for k, v in db.BUSINESS_PROFILES.items()
    ]
    return {
        "user": user,
        "settings": settings,
        "profiles": profiles_meta,
        "license": license_manager.get_license_status(),
        "accounts": accounts,
        "categories": categories,
        "open_shift": dict(open_shift) if open_shift else None,
        "hardware": cfg,
        "today_shamsi": today_shamsi_str(),
        "today_shamsi_int": today_shamsi_int(),
        "lan_url": f"http://{lan_ip}:{port}",
    }

@app.get("/api/search")
def global_search(q: str = "") -> dict[str, Any]:
    term = q.strip()
    if not term:
        return {"products": [], "parties": [], "invoices": []}
    norm = normalize_persian(term)
    like = f"%{norm}%"
    raw_like = f"%{term}%"
    with db.db_session() as conn:
        prods = [dict(r) for r in conn.execute(
            "SELECT id, name, barcode, part_number, sell_price, stock_qty, base_unit FROM products WHERE is_active=1 AND (search_normalized LIKE ? OR barcode LIKE ? OR part_number LIKE ?) LIMIT 8",
            (like, raw_like, raw_like),
        ).fetchall()]
        parties = [dict(r) for r in conn.execute(
            "SELECT id, name, type, phone, balance FROM parties WHERE is_active=1 AND (search_normalized LIKE ? OR phone LIKE ?) LIMIT 6",
            (like, raw_like),
        ).fetchall()]
        invs = [dict(r) for r in conn.execute(
            "SELECT i.id, i.invoice_no, i.type, i.status, i.total_amount, i.shamsi_date, p.name AS party_name FROM invoices i LEFT JOIN parties p ON p.id=i.party_id WHERE i.invoice_no LIKE ? OR i.project_or_contract LIKE ? OR p.search_normalized LIKE ? ORDER BY i.id DESC LIMIT 6",
            (raw_like, like, like),
        ).fetchall()]
        for inv in invs:
            inv["shamsi_date_str"] = format_shamsi_int(inv["shamsi_date"])
    return {"products": prods, "parties": parties, "invoices": invs}

@app.post("/api/onboarding")
async def complete_onboarding(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    body = await request.json()
    btype = str(body.get("business_type", "shop"))
    if btype not in db.BUSINESS_PROFILES:
        btype = "shop"
    store_name = str(body.get("store_name", "")).strip() or "کسب‌وکار من"
    currency = body.get("currency_display", "toman")
    theme = body.get("theme", "ivory")
    with db.db_session() as conn:
        db.apply_profile_preset(conn, btype, store_name)
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('currency_display', ?)", (currency,))
        if theme in ("ivory", "midnight", "emerald", "obsidian"):
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('theme', ?)", (theme,))
        db.log_audit(conn, user, "onboarding", "settings", None, f"پیکربندی صنف {btype} برای {store_name}")
        settings = _get_settings_dict(conn)
    return {"ok": True, "settings": settings}

@app.put("/api/settings")
async def update_settings(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    body = await request.json()
    with db.db_session() as conn:
        if body.get("apply_profile") in db.BUSINESS_PROFILES:
            db.apply_profile_preset(conn, body["apply_profile"], body.get("store_name", ""))
        for k, v in body.items():
            if k in ("apply_profile", "trial_started_at", "last_seen_utc"):
                continue
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (str(k), str(v)))
        db.log_audit(conn, user, "update_settings", "settings", None, "به‌روزرسانی تنظیمات سیستم")
        settings = _get_settings_dict(conn)
    return {"ok": True, "settings": settings}

# ---------------------------------------------------------------------------
# Categories, Products & Stocktaking
# ---------------------------------------------------------------------------
@app.get("/api/categories")
def list_categories() -> list[dict[str, Any]]:
    with db.db_session() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM categories ORDER BY sort_order, name").fetchall()]

@app.post("/api/categories")
async def create_category(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    body = await request.json()
    name = str(body.get("name", "")).strip()
    if not name:
        raise HTTPException(400, "نام دسته‌بندی الزامی است.")
    color = str(body.get("color", "#4f46e5"))
    with db.db_session() as conn:
        conn.execute("INSERT OR IGNORE INTO categories (name, color) VALUES (?, ?)", (name, color))
        row = conn.execute("SELECT * FROM categories WHERE name = ?", (name,)).fetchone()
    return dict(row)

@app.get("/api/products")
def list_products(
    q: str = "",
    category_id: int | None = None,
    stock_filter: str = "",
    include_ingredients: int = 1,
    user: dict[str, Any] = Depends(get_current_user),
) -> list[dict[str, Any]]:
    can_buy = bool(user["permissions"].get("can_see_buy_price", user["role"] == "admin"))
    with db.db_session() as conn:
        sql = """
            SELECT p.*, c.name AS category_name, c.color AS category_color
            FROM products p
            LEFT JOIN categories c ON c.id = p.category_id
            WHERE p.is_active = 1
        """
        params: list[Any] = []
        if not include_ingredients:
            sql += " AND p.product_type != 'ingredient'"
        if category_id:
            sql += " AND p.category_id = ?"
            params.append(category_id)
        if stock_filter == "low":
            sql += " AND p.product_type != 'service' AND p.stock_qty > 0 AND p.stock_qty <= p.min_stock_alert"
        elif stock_filter == "out":
            sql += " AND p.product_type != 'service' AND p.stock_qty <= 0"
        if q.strip():
            norm = normalize_persian(q)
            sql += " AND (p.search_normalized LIKE ? OR p.barcode LIKE ? OR p.part_number LIKE ? OR p.compatibility_spec LIKE ?)"
            like = f"%{norm}%"
            raw_like = f"%{q.strip()}%"
            params.extend([like, raw_like, raw_like, like])
        sql += " ORDER BY p.is_quick_item DESC, p.id DESC LIMIT 500"
        prods = [dict(r) for r in conn.execute(sql, params).fetchall()]

        if prods:
            pids = [p["id"] for p in prods]
            ph = ",".join("?" for _ in pids)
            v_map: dict[int, list[dict[str, Any]]] = {}
            for v in conn.execute(f"SELECT * FROM product_variants WHERE is_active = 1 AND product_id IN ({ph})", pids):
                v_map.setdefault(v["product_id"], []).append(dict(v))
            u_map: dict[int, list[dict[str, Any]]] = {}
            for u in conn.execute(f"SELECT * FROM product_units WHERE product_id IN ({ph})", pids):
                u_map.setdefault(u["product_id"], []).append(dict(u))
            b_map: dict[int, list[dict[str, Any]]] = {}
            for b in conn.execute(
                f"SELECT * FROM inventory_batches WHERE qty_remaining > 0 AND product_id IN ({ph}) ORDER BY expiry_date_shamsi ASC",
                pids,
            ):
                b_map.setdefault(b["product_id"], []).append(dict(b))
            r_map: dict[int, list[dict[str, Any]]] = {}
            for r in conn.execute(
                f"""SELECT rb.*, p2.name AS ingredient_name, p2.base_unit AS ingredient_unit, p2.stock_qty AS ingredient_stock, p2.avg_buy_price AS ingredient_cost
                    FROM recipes_bom rb JOIN products p2 ON p2.id = rb.ingredient_product_id
                    WHERE rb.finished_product_id IN ({ph})""",
                pids,
            ):
                r_map.setdefault(r["finished_product_id"], []).append(dict(r))

            for p in prods:
                p["variants"] = v_map.get(p["id"], [])
                p["units"] = u_map.get(p["id"], [])
                p["batches"] = b_map.get(p["id"], [])
                p["recipe"] = r_map.get(p["id"], [])
                if not can_buy:
                    p["last_buy_price"] = None
                    p["avg_buy_price"] = None
    return prods

@app.post("/api/inventory/stocktake")
async def submit_stocktake(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    """Reconcile physical counted stock vs system stock with discrepancy audit trail."""
    require_write_license()
    if not user["permissions"].get("can_edit_prices", user["role"] == "admin"):
        raise HTTPException(403, "شما مجوز ثبت انبارگردانی را ندارید.")
    b = await request.json()
    entries = b.get("items", [])
    note = str(b.get("note", "انبارگردانی دوره‌ای"))
    adjusted = 0
    summary_diffs = []
    with db.db_session() as conn:
        for e in entries:
            pid = int(e["product_id"])
            counted = float(e["counted_qty"])
            row = conn.execute("SELECT name, stock_qty FROM products WHERE id = ?", (pid,)).fetchone()
            if not row:
                continue
            diff = round(counted - float(row["stock_qty"]), 3)
            if abs(diff) > 1e-6:
                conn.execute("UPDATE products SET stock_qty = ? WHERE id = ?", (counted, pid))
                summary_diffs.append({"id": pid, "name": row["name"], "old": row["stock_qty"], "new": counted, "diff": diff})
                adjusted += 1
        if adjusted > 0:
            db.log_audit(conn, user, "stocktake", "inventory", None, f"{note} — تعدیل موجودی {adjusted} کالا", None, summary_diffs)
    return {"ok": True, "adjusted_count": adjusted, "diffs": summary_diffs}

@app.get("/api/products/scan/{code}")
def scan_barcode(code: str) -> dict[str, Any]:
    bc = code.strip()
    with db.db_session() as conn:
        settings = _get_settings_dict(conn)
        p = conn.execute("SELECT * FROM products WHERE (barcode = ? OR part_number = ?) AND is_active = 1", (bc, bc)).fetchone()
        if p:
            return {"found": True, "match_type": "product", "product": dict(p), "qty": 1.0}
        v = conn.execute(
            """SELECT pv.*, p.name AS product_name, p.sell_price AS base_sell_price, p.wholesale_price, p.vip_price,
                      p.avg_buy_price, p.base_unit, p.kitchen_printer_group
               FROM product_variants pv JOIN products p ON p.id = pv.product_id
               WHERE pv.barcode = ? AND pv.is_active = 1 AND p.is_active = 1""",
            (bc,),
        ).fetchone()
        if v:
            vd = dict(v)
            return {
                "found": True, "match_type": "variant",
                "product": {
                    "id": vd["product_id"], "name": vd["product_name"],
                    "sell_price": vd["sell_price_override"] or vd["base_sell_price"],
                    "wholesale_price": vd["wholesale_price"], "vip_price": vd["vip_price"],
                    "avg_buy_price": vd["avg_buy_price"], "base_unit": vd["base_unit"],
                    "kitchen_printer_group": vd["kitchen_printer_group"],
                },
                "variant": {"id": vd["id"], "variant_name": vd["variant_name"]}, "qty": 1.0,
            }
        u = conn.execute(
            """SELECT pu.*, p.name AS product_name, p.avg_buy_price, p.kitchen_printer_group
               FROM product_units pu JOIN products p ON p.id = pu.product_id
               WHERE pu.barcode = ? AND p.is_active = 1""",
            (bc,),
        ).fetchone()
        if u:
            ud = dict(u)
            return {
                "found": True, "match_type": "unit",
                "product": {
                    "id": ud["product_id"], "name": ud["product_name"],
                    "sell_price": ud["sell_price"], "wholesale_price": ud["sell_price"], "vip_price": ud["sell_price"],
                    "avg_buy_price": int(ud["avg_buy_price"] * ud["conversion_factor"]),
                    "base_unit": ud["unit_name"], "kitchen_printer_group": ud["kitchen_printer_group"],
                },
                "unit": {"id": ud["id"], "unit_name": ud["unit_name"], "conversion_factor": ud["conversion_factor"]}, "qty": 1.0,
            }
        if settings.get("enable_weighted_barcode") == "1":
            parsed = hardware.parse_weighted_barcode(
                bc,
                settings.get("weighted_barcode_prefix", "20,21,22,27,28,29"),
                settings.get("weighted_barcode_mode", "weight_grams"),
            )
            if parsed:
                p2 = conn.execute("SELECT * FROM products WHERE barcode = ? AND is_active = 1", (parsed["plu"],)).fetchone()
                if p2:
                    p2d = dict(p2)
                    qty = parsed["qty"]
                    if parsed["mode"] == "price" and p2d["sell_price"] > 0:
                        qty = round(parsed["total_price_rial"] / p2d["sell_price"], 3)
                    return {"found": True, "match_type": "weighted", "product": p2d, "qty": qty}
    return {"found": False, "message": f"کالایی با بارکد یا کد فنی «{bc}» یافت نشد."}

@app.post("/api/products")
async def create_product(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    name = str(b.get("name", "")).strip()
    if not name:
        raise HTTPException(400, "نام کالا الزامی است.")
    barcode = str(b.get("barcode", "")).strip() or None
    part_no = str(b.get("part_number", "")).strip()
    spec = str(b.get("compatibility_spec", "")).strip()
    buy_price = int(b.get("buy_price", 0))
    sell_price = int(b.get("sell_price", 0))
    ws_price = int(b.get("wholesale_price") or sell_price)
    vip_price = int(b.get("vip_price") or ws_price or sell_price)
    stock_qty = float(b.get("stock_qty", 0))
    with db.db_session() as conn:
        try:
            cur = conn.execute(
                """INSERT INTO products
                   (category_id, name, search_normalized, barcode, sku, part_number, compatibility_spec,
                    product_type, base_unit, last_buy_price, avg_buy_price, sell_price, wholesale_price, vip_price,
                    stock_qty, min_stock_alert, min_order_qty, max_order_qty,
                    is_quick_item, kitchen_printer_group, warranty_months, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    b.get("category_id") or None, name, normalize_persian(f"{name} {part_no} {spec}"),
                    barcode, str(b.get("sku", "")).strip(), part_no, spec,
                    b.get("product_type", "goods"), str(b.get("base_unit", "عدد")).strip() or "عدد",
                    buy_price, buy_price, sell_price, ws_price, vip_price,
                    stock_qty, float(b.get("min_stock_alert", 5)),
                    float(b.get("min_order_qty", 0)), float(b.get("max_order_qty", 0)),
                    1 if b.get("is_quick_item") else 0, b.get("kitchen_printer_group", "kitchen"),
                    int(b.get("warranty_months", 0)), utc_now_iso(),
                ),
            )
            pid = cur.lastrowid
        except Exception as exc:
            raise HTTPException(400, f"خطا در ثبت کالا (احتمالاً بارکد تکراری است): {exc}") from exc

        exp_int = parse_shamsi_to_int(b.get("expiry_date"))
        if exp_int and stock_qty > 0:
            conn.execute(
                """INSERT INTO inventory_batches (product_id, batch_or_serial, expiry_date_shamsi, buy_price, qty_initial, qty_remaining, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (pid, str(b.get("batch_or_serial", "INIT")), exp_int, buy_price, stock_qty, stock_qty, utc_now_iso()),
            )
        db.log_audit(conn, user, "create_product", "product", pid, f"تعریف کالا: {name}")
        row = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
    return dict(row)

@app.put("/api/products/{pid}")
async def update_product(pid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    if not user["permissions"].get("can_edit_prices", user["role"] == "admin"):
        raise HTTPException(403, "شما مجوز ویرایش کالا و قیمت را ندارید.")
    b = await request.json()
    with db.db_session() as conn:
        old = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
        if not old:
            raise HTTPException(404, "کالا یافت نشد.")
        old_d = dict(old)
        name = str(b.get("name", old_d["name"])).strip()
        barcode = str(b.get("barcode", old_d["barcode"] or "")).strip() or None
        part_no = str(b.get("part_number", old_d.get("part_number", ""))).strip()
        spec = str(b.get("compatibility_spec", old_d.get("compatibility_spec", ""))).strip()
        buy_price = int(b.get("buy_price", old_d["last_buy_price"]))
        sell_price = int(b.get("sell_price", old_d["sell_price"]))
        ws_price = int(b.get("wholesale_price", old_d.get("wholesale_price") or sell_price))
        vip_price = int(b.get("vip_price", old_d.get("vip_price") or ws_price))
        conn.execute(
            """UPDATE products SET
               category_id=?, name=?, search_normalized=?, barcode=?, part_number=?, compatibility_spec=?,
               product_type=?, base_unit=?, last_buy_price=?, avg_buy_price=?, sell_price=?,
               wholesale_price=?, vip_price=?, stock_qty=?, min_stock_alert=?, min_order_qty=?, max_order_qty=?,
               is_quick_item=?, kitchen_printer_group=?, warranty_months=?
               WHERE id=?""",
            (
                b.get("category_id", old_d["category_id"]) or None,
                name, normalize_persian(f"{name} {part_no} {spec}"), barcode, part_no, spec,
                b.get("product_type", old_d["product_type"]), b.get("base_unit", old_d["base_unit"]),
                buy_price, int(b.get("avg_buy_price", buy_price)), sell_price, ws_price, vip_price,
                float(b.get("stock_qty", old_d["stock_qty"])),
                float(b.get("min_stock_alert", old_d["min_stock_alert"])),
                float(b.get("min_order_qty", old_d.get("min_order_qty", 0))),
                float(b.get("max_order_qty", old_d.get("max_order_qty", 0))),
                1 if b.get("is_quick_item", old_d["is_quick_item"]) else 0,
                b.get("kitchen_printer_group", old_d["kitchen_printer_group"]),
                int(b.get("warranty_months", old_d["warranty_months"])),
                pid,
            ),
        )
        db.log_audit(conn, user, "update_product", "product", pid, f"ویرایش کالا {name}", {"sell": old_d["sell_price"]}, {"sell": sell_price})
        row = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
    return dict(row)

@app.delete("/api/products/{pid}")
def delete_product(pid: int, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    if user["role"] != "admin":
        raise HTTPException(403, "فقط مدیر می‌تواند کالا را حذف کند.")
    with db.db_session() as conn:
        conn.execute("UPDATE products SET is_active = 0 WHERE id = ?", (pid,))
        db.log_audit(conn, user, "delete_product", "product", pid, "غیرفعال‌سازی کالا")
    return {"ok": True}

@app.post("/api/products/bulk-price")
async def bulk_price_update(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    if not user["permissions"].get("can_edit_prices", user["role"] == "admin"):
        raise HTTPException(403, "شما مجوز تغییر گروهی قیمت را ندارید.")
    b = await request.json()
    percent = float(b.get("percent", 0))
    category_id = b.get("category_id")
    round_step_rial = max(1, int(b.get("round_step_rial", 5000)))
    with db.db_session() as conn:
        sql = "SELECT id, sell_price, wholesale_price, vip_price FROM products WHERE is_active = 1 AND product_type != 'ingredient'"
        params: list[Any] = []
        if category_id:
            sql += " AND category_id = ?"
            params.append(int(category_id))
        rows = conn.execute(sql, params).fetchall()
        updated = 0
        mult = 1.0 + percent / 100.0
        for r in rows:
            ns = max(0, int(round((r["sell_price"] * mult) / round_step_rial) * round_step_rial))
            nw = max(0, int(round(((r["wholesale_price"] or r["sell_price"]) * mult) / round_step_rial) * round_step_rial))
            nv = max(0, int(round(((r["vip_price"] or r["sell_price"]) * mult) / round_step_rial) * round_step_rial))
            conn.execute("UPDATE products SET sell_price=?, wholesale_price=?, vip_price=? WHERE id=?", (ns, nw, nv, r["id"]))
            updated += 1
        db.log_audit(conn, user, "bulk_price", "product", None, f"تغییر قیمت گروهی {percent}% برای {updated} کالا")
    return {"ok": True, "updated_count": updated}

@app.post("/api/products/{pid}/variants")
async def add_variant(pid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    with db.db_session() as conn:
        cur = conn.execute(
            "INSERT INTO product_variants (product_id, variant_name, barcode, sell_price_override, stock_qty) VALUES (?, ?, ?, ?, ?)",
            (pid, b["variant_name"], b.get("barcode") or None, b.get("sell_price_override") or None, float(b.get("stock_qty", 0))),
        )
        total = conn.execute("SELECT COALESCE(SUM(stock_qty),0) FROM product_variants WHERE product_id=? AND is_active=1", (pid,)).fetchone()[0]
        conn.execute("UPDATE products SET stock_qty = ? WHERE id = ?", (total, pid))
        row = conn.execute("SELECT * FROM product_variants WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)

@app.post("/api/products/{pid}/units")
async def add_unit(pid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    with db.db_session() as conn:
        cur = conn.execute(
            "INSERT INTO product_units (product_id, unit_name, conversion_factor, barcode, sell_price) VALUES (?, ?, ?, ?, ?)",
            (pid, b["unit_name"], float(b["conversion_factor"]), b.get("barcode") or None, int(b["sell_price"])),
        )
        row = conn.execute("SELECT * FROM product_units WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)

@app.post("/api/products/{pid}/batches")
async def add_batch(pid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    exp_int = parse_shamsi_to_int(b.get("expiry_date"))
    qty = float(b.get("qty", 0))
    buy_price = int(b.get("buy_price", 0))
    with db.db_session() as conn:
        cur = conn.execute(
            """INSERT INTO inventory_batches (product_id, batch_or_serial, expiry_date_shamsi, buy_price, qty_initial, qty_remaining, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (pid, str(b.get("batch_or_serial", "")), exp_int, buy_price, qty, qty, utc_now_iso()),
        )
        if b.get("add_to_stock"):
            conn.execute("UPDATE products SET stock_qty = stock_qty + ? WHERE id = ?", (qty, pid))
        row = conn.execute("SELECT * FROM inventory_batches WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)

@app.post("/api/products/{pid}/recipe")
async def save_recipe(pid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    ingredients = b.get("ingredients", [])
    with db.db_session() as conn:
        conn.execute("DELETE FROM recipes_bom WHERE finished_product_id = ?", (pid,))
        total_cost = 0
        for ing in ingredients:
            ing_id = int(ing["ingredient_product_id"])
            qty_req = float(ing["qty_required"])
            if qty_req <= 0:
                continue
            conn.execute(
                "INSERT INTO recipes_bom (finished_product_id, ingredient_product_id, qty_required) VALUES (?, ?, ?)",
                (pid, ing_id, qty_req),
            )
            row = conn.execute("SELECT avg_buy_price FROM products WHERE id = ?", (ing_id,)).fetchone()
            if row:
                total_cost += int(row["avg_buy_price"] * qty_req)
        conn.execute("UPDATE products SET product_type = 'recipe', avg_buy_price = ?, last_buy_price = ? WHERE id = ?", (total_cost, total_cost, pid))
    return {"ok": True, "calculated_cost_rial": total_cost}

# ---------------------------------------------------------------------------
# Production Orders (Factory & Workshop)
# ---------------------------------------------------------------------------
@app.get("/api/production-orders")
def list_production_orders() -> list[dict[str, Any]]:
    with db.db_session() as conn:
        rows = conn.execute("SELECT * FROM production_orders ORDER BY id DESC LIMIT 100").fetchall()
        res = []
        for r in rows:
            d = dict(r)
            d["shamsi_date_str"] = format_shamsi_int(d["shamsi_date"])
            res.append(d)
        return res

@app.post("/api/production-orders")
async def create_production_order(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    pid = int(b["finished_product_id"])
    qty = float(b.get("qty_produced", 0))
    overhead_cost = int(b.get("overhead_cost", 0))
    notes = str(b.get("notes", ""))
    if qty <= 0:
        raise HTTPException(400, "تعداد تولید باید بزرگ‌تر از صفر باشد.")

    with db.db_session() as conn:
        prod = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
        if not prod:
            raise HTTPException(404, "محصول نهایی یافت نشد.")
        bom = conn.execute(
            """SELECT rb.ingredient_product_id, rb.qty_required, p.name, p.stock_qty, p.avg_buy_price
               FROM recipes_bom rb JOIN products p ON p.id = rb.ingredient_product_id
               WHERE rb.finished_product_id = ?""",
            (pid,),
        ).fetchall()
        if not bom:
            raise HTTPException(400, "برای این محصول هنوز فرمول تولید (BOM) تعریف نشده است.")

        raw_total_cost = 0
        for item in bom:
            needed = float(item["qty_required"]) * qty
            conn.execute("UPDATE products SET stock_qty = stock_qty - ? WHERE id = ?", (needed, item["ingredient_product_id"]))
            raw_total_cost += int(round(needed * int(item["avg_buy_price"])))

        total_batch_cost = raw_total_cost + overhead_cost
        unit_cost = int(round(total_batch_cost / qty))

        old_qty = max(0.0, float(prod["stock_qty"]))
        old_avg = int(prod["avg_buy_price"])
        new_avg = int(((old_qty * old_avg) + total_batch_cost) / max(0.001, old_qty + qty))

        conn.execute(
            "UPDATE products SET stock_qty = stock_qty + ?, last_buy_price = ?, avg_buy_price = ? WHERE id = ?",
            (qty, unit_cost, new_avg, pid),
        )
        seq = conn.execute("SELECT COUNT(*) FROM production_orders").fetchone()[0] + 101
        today = today_shamsi_int()
        batch_no = f"PRD-{today}-{seq}"
        cur = conn.execute(
            """INSERT INTO production_orders
               (batch_no, finished_product_id, finished_product_name, qty_produced, raw_material_cost,
                overhead_cost, total_unit_cost, user_id, shamsi_date, notes, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'completed', ?)""",
            (batch_no, pid, prod["name"], qty, raw_total_cost, overhead_cost, unit_cost, user["id"], today, notes, utc_now_iso()),
        )
        db.log_audit(conn, user, "production_order", "production", cur.lastrowid, f"تولید {qty} {prod['base_unit']} از {prod['name']} (بچ {batch_no})")
        row = dict(conn.execute("SELECT * FROM production_orders WHERE id = ?", (cur.lastrowid,)).fetchone())
        row["shamsi_date_str"] = format_shamsi_int(row["shamsi_date"])
    return {"ok": True, "order": row}

@app.post("/api/products/import-excel")
async def import_products_excel(
    file: UploadFile = File(...),
    price_unit: str = "toman",
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    require_write_license()
    content = await file.read()
    try:
        items = excel_io.parse_products_file(content, file.filename or "import.xlsx", price_unit=price_unit)
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc
    imported = 0
    updated = 0
    now = utc_now_iso()
    with db.db_session() as conn:
        for it in items:
            conn.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (it["category"],))
            cid = conn.execute("SELECT id FROM categories WHERE name = ?", (it["category"],)).fetchone()["id"]
            bc = it["barcode"] or None
            existing = conn.execute("SELECT id FROM products WHERE barcode = ?", (bc,)).fetchone() if bc else None
            if existing:
                conn.execute(
                    "UPDATE products SET name=?, search_normalized=?, sell_price=?, wholesale_price=?, last_buy_price=?, stock_qty=? WHERE id=?",
                    (it["name"], normalize_persian(it["name"]), it["sell_price"], it["sell_price"], it["buy_price"], it["stock_qty"], existing["id"]),
                )
                updated += 1
            else:
                conn.execute(
                    """INSERT INTO products
                       (category_id, name, search_normalized, barcode, base_unit, last_buy_price, avg_buy_price, sell_price, wholesale_price, vip_price, stock_qty, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (cid, it["name"], normalize_persian(it["name"]), bc, it["base_unit"], it["buy_price"], it["buy_price"], it["sell_price"], it["sell_price"], it["sell_price"], it["stock_qty"], now),
                )
                imported += 1
        db.log_audit(conn, user, "excel_import", "product", None, f"ورود اکسل: {imported} جدید، {updated} به‌روزرسانی")
    return {"ok": True, "imported": imported, "updated": updated}

@app.get("/api/products/export-excel")
def export_products_excel(user: dict[str, Any] = Depends(get_current_user)) -> Response:
    can_buy = bool(user["permissions"].get("can_see_buy_price", user["role"] == "admin"))
    with db.db_session() as conn:
        settings = _get_settings_dict(conn)
        div = 10 if settings.get("currency_display") == "toman" else 1
        unit_lbl = "تومان" if div == 10 else "ریال"
        rows = conn.execute(
            """SELECT p.*, c.name AS cat_name FROM products p
               LEFT JOIN categories c ON c.id = p.category_id
               WHERE p.is_active = 1 ORDER BY p.id"""
        ).fetchall()
    headers = ["نام کالا", "بارکد", "کد فنی", "مشخصات/سازگاری", "دسته‌بندی", "واحد", f"قیمت فروش ({unit_lbl})", f"قیمت عمده ({unit_lbl})", "موجودی"]
    if can_buy:
        headers.insert(6, f"قیمت خرید ({unit_lbl})")
    data = []
    for r in rows:
        row_v = [r["name"], r["barcode"] or "", r["part_number"] or "", r["compatibility_spec"] or "", r["cat_name"] or "", r["base_unit"],
                 int(r["sell_price"] // div), int((r["wholesale_price"] or r["sell_price"]) // div), r["stock_qty"]]
        if can_buy:
            row_v.insert(6, int(r["last_buy_price"] // div))
        data.append(row_v)
    blob = excel_io.export_rows_xlsx("لیست کالاها", headers, data)
    ext = "xlsx" if excel_io.HAS_OPENPYXL else "csv"
    return Response(
        content=blob,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" if ext == "xlsx" else "text/csv",
        headers={"Content-Disposition": f'attachment; filename="products_{today_shamsi_int()}.{ext}"'},
    )

# ---------------------------------------------------------------------------
# Restaurant Tables
# ---------------------------------------------------------------------------
@app.get("/api/tables")
def list_tables() -> list[dict[str, Any]]:
    with db.db_session() as conn:
        rows = conn.execute(
            """SELECT t.*, i.total_amount AS current_total, i.invoice_no AS current_invoice_no
               FROM restaurant_tables t
               LEFT JOIN invoices i ON i.id = t.current_invoice_id
               ORDER BY t.hall_name, t.id"""
        ).fetchall()
        return [dict(r) for r in rows]

@app.post("/api/tables")
async def create_table(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    with db.db_session() as conn:
        cur = conn.execute(
            "INSERT INTO restaurant_tables (hall_name, table_number, capacity) VALUES (?, ?, ?)",
            (b.get("hall_name", "سالن اصلی"), b["table_number"], int(b.get("capacity", 4))),
        )
        return dict(conn.execute("SELECT * FROM restaurant_tables WHERE id = ?", (cur.lastrowid,)).fetchone())

@app.post("/api/tables/{tid}/transfer")
async def transfer_table(tid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    target_id = int(b["target_table_id"])
    with db.db_session() as conn:
        src = conn.execute("SELECT * FROM restaurant_tables WHERE id = ?", (tid,)).fetchone()
        dst = conn.execute("SELECT * FROM restaurant_tables WHERE id = ?", (target_id,)).fetchone()
        if not src or not dst or not src["current_invoice_id"]:
            raise HTTPException(400, "میز مبدا سفارش باز ندارد.")
        if dst["status"] == "occupied" and dst["current_invoice_id"]:
            src_inv = src["current_invoice_id"]
            dst_inv = dst["current_invoice_id"]
            conn.execute("UPDATE invoice_items SET invoice_id = ? WHERE invoice_id = ?", (dst_inv, src_inv))
            new_sub = conn.execute("SELECT COALESCE(SUM(line_total),0) FROM invoice_items WHERE invoice_id = ?", (dst_inv,)).fetchone()[0]
            conn.execute("UPDATE invoices SET subtotal = ?, total_amount = ? WHERE id = ?", (new_sub, new_sub, dst_inv))
            conn.execute("UPDATE invoices SET status = 'void', notes = 'ادغام با میز مقصد' WHERE id = ?", (src_inv,))
            conn.execute("UPDATE restaurant_tables SET status = 'free', current_invoice_id = NULL WHERE id = ?", (tid,))
            return {"ok": True, "action": "merged", "invoice_id": dst_inv}
        conn.execute("UPDATE invoices SET table_id = ? WHERE id = ?", (target_id, src["current_invoice_id"]))
        conn.execute("UPDATE restaurant_tables SET status = 'occupied', current_invoice_id = ? WHERE id = ?", (src["current_invoice_id"], target_id))
        conn.execute("UPDATE restaurant_tables SET status = 'free', current_invoice_id = NULL WHERE id = ?", (tid,))
        return {"ok": True, "action": "transferred", "invoice_id": src["current_invoice_id"]}

# ---------------------------------------------------------------------------
# Invoices, Proforma Quotes & POS Engine
# ---------------------------------------------------------------------------
def _deduct_stock_for_sale(conn: Any, item: dict[str, Any], sign: float = -1.0) -> int:
    pid = int(item["product_id"])
    qty_base = float(item["qty"]) * float(item.get("conversion_factor", 1.0))
    prod = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
    if not prod:
        return 0
    unit_cost = int(prod["avg_buy_price"] or prod["last_buy_price"] or 0) * float(item.get("conversion_factor", 1.0))
    settings = _get_settings_dict(conn)
    use_batch_production = settings.get("enable_production") == "1"

    if prod["product_type"] == "recipe" and not use_batch_production:
        bom_rows = conn.execute(
            """SELECT rb.ingredient_product_id, rb.qty_required, p.avg_buy_price
               FROM recipes_bom rb JOIN products p ON p.id = rb.ingredient_product_id
               WHERE rb.finished_product_id = ?""",
            (pid,),
        ).fetchall()
        if bom_rows:
            bom_cost = 0
            for br in bom_rows:
                conn.execute(
                    "UPDATE products SET stock_qty = stock_qty + ? WHERE id = ?",
                    (sign * qty_base * float(br["qty_required"]), br["ingredient_product_id"]),
                )
                bom_cost += int(float(br["qty_required"]) * int(br["avg_buy_price"]))
            unit_cost = bom_cost
    elif prod["product_type"] != "service":
        conn.execute("UPDATE products SET stock_qty = stock_qty + ? WHERE id = ?", (sign * qty_base, pid))
        if item.get("variant_id"):
            conn.execute(
                "UPDATE product_variants SET stock_qty = stock_qty + ? WHERE id = ?",
                (sign * qty_base, int(item["variant_id"])),
            )
        if sign < 0:
            rem = qty_base
            batches = conn.execute(
                "SELECT id, qty_remaining FROM inventory_batches WHERE product_id = ? AND qty_remaining > 0 ORDER BY COALESCE(expiry_date_shamsi, 99999999) ASC, id ASC",
                (pid,),
            ).fetchall()
            for bt in batches:
                if rem <= 0:
                    break
                take = min(rem, float(bt["qty_remaining"]))
                conn.execute("UPDATE inventory_batches SET qty_remaining = qty_remaining - ? WHERE id = ?", (take, bt["id"]))
                rem -= take
    return int(round(unit_cost))

@app.get("/api/invoices")
def list_invoices(
    inv_type: str = "",
    status: str = "",
    q: str = "",
    limit: int = 120,
    user: dict[str, Any] = Depends(get_current_user),
) -> list[dict[str, Any]]:
    can_profit = bool(user["permissions"].get("can_see_profit", user["role"] == "admin"))
    with db.db_session() as conn:
        sql = """
            SELECT i.*, p.name AS party_name, t.table_number, u.full_name AS cashier_name
            FROM invoices i
            LEFT JOIN parties p ON p.id = i.party_id
            LEFT JOIN restaurant_tables t ON t.id = i.table_id
            LEFT JOIN users u ON u.id = i.user_id
            WHERE 1=1
        """
        params: list[Any] = []
        if inv_type:
            sql += " AND i.type = ?"
            params.append(inv_type)
        if status:
            sql += " AND i.status = ?"
            params.append(status)
        if q.strip():
            norm = normalize_persian(q)
            sql += " AND (i.invoice_no LIKE ? OR p.search_normalized LIKE ? OR i.project_or_contract LIKE ?)"
            params.extend([f"%{q.strip()}%", f"%{norm}%", f"%{norm}%"])
        sql += " ORDER BY i.id DESC LIMIT ?"
        params.append(min(limit, 500))
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
        for r in rows:
            r["shamsi_date_str"] = format_shamsi_int(r["shamsi_date"])
            if not can_profit:
                r["profit_amount"] = None
    return rows

@app.get("/api/invoices/{inv_id}")
def get_invoice(inv_id: int, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with db.db_session() as conn:
        inv = conn.execute(
            """SELECT i.*, p.name AS party_name, p.phone AS party_phone, p.address AS party_address,
                      t.table_number, u.full_name AS cashier_name
               FROM invoices i
               LEFT JOIN parties p ON p.id = i.party_id
               LEFT JOIN restaurant_tables t ON t.id = i.table_id
               LEFT JOIN users u ON u.id = i.user_id
               WHERE i.id = ?""",
            (inv_id,),
        ).fetchone()
        if not inv:
            raise HTTPException(404, "فاکتور یافت نشد.")
        items = [dict(r) for r in conn.execute("SELECT * FROM invoice_items WHERE invoice_id = ? ORDER BY id", (inv_id,)).fetchall()]
        settings = _get_settings_dict(conn)
    res = dict(inv)
    res["shamsi_date_str"] = format_shamsi_int(res["shamsi_date"])
    res["items"] = items
    res["store"] = {
        "name": settings.get("store_name", ""),
        "phone": settings.get("store_phone", ""),
        "address": settings.get("store_address", ""),
        "instagram": settings.get("store_instagram", ""),
        "national_id": settings.get("store_national_id", ""),
        "footer": settings.get("receipt_footer", ""),
    }
    return res

@app.post("/api/invoices")
async def create_or_finalize_invoice(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    inv_type = b.get("type", "sale")
    status = b.get("status", "finalized")  # finalized | draft_hold | open_table | proforma
    items = b.get("items", [])
    if not items:
        raise HTTPException(400, "حداقل یک قلم کالا در فاکتور لازم است.")

    existing_id = b.get("existing_invoice_id")
    party_id = b.get("party_id") or None
    table_id = b.get("table_id") or None
    courier_id = b.get("courier_id") or None
    order_channel = b.get("order_channel", "in_store")
    price_tier = b.get("price_tier", "retail")
    vehicle_type = str(b.get("vehicle_type", "")).strip()
    driver_name = str(b.get("driver_name", "")).strip()
    vehicle_plate = str(b.get("vehicle_plate", "")).strip()
    freight_cost = int(b.get("freight_cost", 0))
    weighbridge_weight = float(b.get("weighbridge_weight", 0))
    project_or_contract = str(b.get("project_or_contract", "")).strip()
    discount_amount = int(b.get("discount_amount", 0))
    tax_amount = int(b.get("tax_amount", 0))
    extra_fee = int(b.get("service_or_packaging_fee", 0))
    notes = str(b.get("notes", ""))
    payments = b.get("payments", [])

    today_int = today_shamsi_int()
    now_iso = utc_now_iso()
    hour = datetime.datetime.now().hour

    with db.db_session() as conn:
        open_shift = conn.execute("SELECT id FROM shifts WHERE status = 'open' ORDER BY id DESC LIMIT 1").fetchone()
        shift_id = open_shift["id"] if open_shift else None

        subtotal = 0
        total_cost = 0
        prepared_items = []
        for it in items:
            qty = float(it["qty"])
            unit_price = int(it["unit_price"])
            line_disc = int(it.get("discount_amount", 0))
            line_total = max(0, int(round(qty * unit_price)) - line_disc)
            subtotal += line_total
            prepared_items.append({**it, "qty": qty, "unit_price": unit_price, "discount_amount": line_disc, "line_total": line_total})

        total_amount = max(0, subtotal - discount_amount + tax_amount + extra_fee + freight_cost)
        paid_amount = sum(int(p.get("amount", 0)) for p in payments) if status == "finalized" else 0
        pay_summary = " + ".join(f"{p.get('method')}: {int(p.get('amount', 0))}" for p in payments if int(p.get("amount", 0)) > 0)

        if existing_id:
            inv_id = int(existing_id)
            old_inv = conn.execute("SELECT * FROM invoices WHERE id = ?", (inv_id,)).fetchone()
            if not old_inv or old_inv["status"] == "finalized":
                raise HTTPException(400, "فاکتور قبلاً نهایی شده است.")
            inv_no = old_inv["invoice_no"]
            if old_inv["status"] == "proforma" and status == "finalized":
                seq = conn.execute("SELECT COUNT(*) FROM invoices").fetchone()[0] + 1001
                inv_no = f"S-{today_int}-{seq}"
            conn.execute("DELETE FROM invoice_items WHERE invoice_id = ?", (inv_id,))
            conn.execute(
                """UPDATE invoices SET invoice_no=?, type=?, status=?, party_id=?, shift_id=?, user_id=?, table_id=?,
                   order_channel=?, courier_id=?, price_tier=?, vehicle_type=?, driver_name=?, vehicle_plate=?,
                   freight_cost=?, weighbridge_weight=?, project_or_contract=?,
                   subtotal=?, discount_amount=?, tax_amount=?, service_or_packaging_fee=?,
                   total_amount=?, paid_amount=?, payment_summary=?, notes=?
                   WHERE id=?""",
                (inv_no, inv_type, status, party_id, shift_id, user["id"], table_id, order_channel, courier_id,
                 price_tier, vehicle_type, driver_name, vehicle_plate, freight_cost, weighbridge_weight, project_or_contract,
                 subtotal, discount_amount, tax_amount, extra_fee, total_amount, paid_amount, pay_summary, notes, inv_id),
            )
        else:
            seq = conn.execute("SELECT COUNT(*) FROM invoices").fetchone()[0] + 1001
            prefix = "PF" if status == "proforma" else {"sale": "S", "purchase": "P", "sale_return": "R", "waste": "W"}.get(inv_type, "S")
            inv_no = f"{prefix}-{today_int}-{seq}"
            cur = conn.execute(
                """INSERT INTO invoices
                   (invoice_no, type, status, party_id, shift_id, user_id, table_id, order_channel, courier_id,
                    price_tier, vehicle_type, driver_name, vehicle_plate, freight_cost, weighbridge_weight, project_or_contract,
                    subtotal, discount_amount, tax_amount, service_or_packaging_fee, total_amount, paid_amount,
                    payment_summary, notes, shamsi_date, hour_of_day, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (inv_no, inv_type, status, party_id, shift_id, user["id"], table_id, order_channel, courier_id,
                 price_tier, vehicle_type, driver_name, vehicle_plate, freight_cost, weighbridge_weight, project_or_contract,
                 subtotal, discount_amount, tax_amount, extra_fee, total_amount, paid_amount,
                 pay_summary, notes, today_int, hour, now_iso),
            )
            inv_id = cur.lastrowid

        for it in prepared_items:
            cost_snap = 0
            if status == "finalized":
                if inv_type == "sale":
                    cost_snap = _deduct_stock_for_sale(conn, it, sign=-1.0)
                elif inv_type == "sale_return":
                    cost_snap = _deduct_stock_for_sale(conn, it, sign=+1.0)
                elif inv_type == "waste":
                    cost_snap = _deduct_stock_for_sale(conn, it, sign=-1.0)
                elif inv_type == "purchase":
                    pid = int(it["product_id"])
                    qty_base = float(it["qty"]) * float(it.get("conversion_factor", 1.0))
                    prod = conn.execute("SELECT stock_qty, avg_buy_price FROM products WHERE id = ?", (pid,)).fetchone()
                    if prod:
                        old_qty = max(0.0, float(prod["stock_qty"]))
                        old_avg = int(prod["avg_buy_price"])
                        buy_u = int(it["unit_price"] / max(1.0, float(it.get("conversion_factor", 1.0))))
                        new_avg = int(((old_qty * old_avg) + (qty_base * buy_u)) / max(0.001, old_qty + qty_base))
                        conn.execute("UPDATE products SET stock_qty = stock_qty + ?, last_buy_price = ?, avg_buy_price = ? WHERE id = ?", (qty_base, buy_u, new_avg, pid))
                        if it.get("new_sell_price"):
                            conn.execute("UPDATE products SET sell_price = ? WHERE id = ?", (int(it["new_sell_price"]), pid))
                        if it.get("expiry_date"):
                            exp_i = parse_shamsi_to_int(it["expiry_date"])
                            conn.execute(
                                "INSERT INTO inventory_batches (product_id, batch_or_serial, expiry_date_shamsi, buy_price, qty_initial, qty_remaining, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                                (pid, str(it.get("serial_number", inv_no)), exp_i, buy_u, qty_base, qty_base, now_iso),
                            )
                    cost_snap = int(it["unit_price"])

            total_cost += int(round(cost_snap * float(it["qty"])))
            conn.execute(
                """INSERT INTO invoice_items
                   (invoice_id, product_id, product_name, variant_id, variant_name, unit_id, unit_name,
                    conversion_factor, serial_number, qty, unit_price, cost_price_snapshot, discount_amount,
                    line_total, item_note, kitchen_printer_group, kitchen_printed)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    inv_id, int(it["product_id"]), str(it.get("product_name", "")),
                    it.get("variant_id") or None, str(it.get("variant_name", "")),
                    it.get("unit_id") or None, str(it.get("unit_name", "عدد")),
                    float(it.get("conversion_factor", 1.0)), str(it.get("serial_number", "")),
                    float(it["qty"]), int(it["unit_price"]), cost_snap, int(it["discount_amount"]),
                    int(it["line_total"]), str(it.get("item_note", "")),
                    str(it.get("kitchen_printer_group", "kitchen")), int(it.get("kitchen_printed", 0)),
                ),
            )

        if status == "finalized":
            profit_amount = 0
            if inv_type == "sale":
                profit_amount = (subtotal - discount_amount) - total_cost
            elif inv_type == "sale_return":
                profit_amount = -((subtotal - discount_amount) - total_cost)
            elif inv_type == "waste":
                profit_amount = -total_cost
            conn.execute("UPDATE invoices SET profit_amount = ? WHERE id = ?", (profit_amount, inv_id))

            tx_dir = "in" if inv_type == "sale" else "out"
            tx_cat = {"sale": "فروش", "purchase": "خرید کالا", "sale_return": "مرجوعی فروش", "waste": "ضایعات"}.get(inv_type, "فروش")
            for p in payments:
                amt = int(p.get("amount", 0))
                if amt <= 0:
                    continue
                acc_id = p.get("account_id")
                method = p.get("method", "cash")
                if not acc_id:
                    acc_row = conn.execute("SELECT id FROM accounts WHERE type = ? ORDER BY is_default DESC LIMIT 1", ("pos" if method == "pos" else "cash",)).fetchone()
                    acc_id = acc_row["id"] if acc_row else 1
                delta = amt if tx_dir == "in" else -amt
                conn.execute("UPDATE accounts SET current_balance = current_balance + ? WHERE id = ?", (delta, acc_id))
                conn.execute(
                    """INSERT INTO transactions (account_id, party_id, invoice_id, shift_id, user_id, category, direction, amount, method, shamsi_date, note, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (acc_id, party_id, inv_id, shift_id, user["id"], tx_cat, tx_dir, amt, method, today_int, f"فاکتور {inv_no}", now_iso),
                )

            unpaid = total_amount - paid_amount
            if party_id:
                if inv_type == "sale":
                    if unpaid != 0:
                        conn.execute("UPDATE parties SET balance = balance + ? WHERE id = ?", (unpaid, party_id))
                    pts = int(total_amount // 1000000)
                    if pts > 0:
                        conn.execute("UPDATE parties SET loyalty_points = loyalty_points + ? WHERE id = ?", (pts, party_id))
                elif inv_type in ("purchase", "sale_return") and unpaid != 0:
                    conn.execute("UPDATE parties SET balance = balance - ? WHERE id = ?", (unpaid, party_id))

            inst_cfg = b.get("installment_plan")
            if inst_cfg and party_id and unpaid > 0 and inv_type == "sale":
                count = max(1, int(inst_cfg.get("count", 3)))
                interest_pct = float(inst_cfg.get("interest_percent", 0))
                interval_days = max(7, int(inst_cfg.get("interval_days", 30)))
                total_with_int = int(round(unpaid * (1.0 + interest_pct / 100.0)))
                per_inst = total_with_int // count
                for idx in range(1, count + 1):
                    amt_i = per_inst if idx < count else total_with_int - per_inst * (count - 1)
                    due = add_days_shamsi(today_int, interval_days * idx)
                    conn.execute(
                        "INSERT INTO installments (invoice_id, party_id, installment_no, due_date_shamsi, amount, note) VALUES (?, ?, ?, ?, ?, ?)",
                        (inv_id, party_id, idx, due, amt_i, f"قسط {idx} از {count} فاکتور {inv_no}"),
                    )

            if table_id:
                conn.execute("UPDATE restaurant_tables SET status = 'free', current_invoice_id = NULL WHERE id = ?", (table_id,))
        elif status == "open_table" and table_id:
            conn.execute("UPDATE restaurant_tables SET status = 'occupied', current_invoice_id = ? WHERE id = ?", (inv_id, table_id))

        db.log_audit(conn, user, f"invoice_{status}", "invoice", inv_id, f"ثبت {status}/{inv_type} شماره {inv_no} به مبلغ {total_amount} ریال")

    return {"ok": True, "invoice_id": inv_id, "invoice_no": inv_no, "total_amount": total_amount}

@app.post("/api/invoices/{inv_id}/void")
async def void_invoice(inv_id: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    if not user["permissions"].get("can_void_invoice", user["role"] == "admin"):
        raise HTTPException(403, "شما مجوز ابطال فاکتور را ندارید.")
    b = await request.json()
    reason = str(b.get("reason", "ابطال توسط کاربر"))
    with db.db_session() as conn:
        inv = conn.execute("SELECT * FROM invoices WHERE id = ?", (inv_id,)).fetchone()
        if not inv or inv["status"] == "void":
            raise HTTPException(400, "فاکتور قابل ابطال نیست.")
        if inv["status"] == "finalized":
            items = [dict(r) for r in conn.execute("SELECT * FROM invoice_items WHERE invoice_id = ?", (inv_id,)).fetchall()]
            if inv["type"] == "sale":
                for it in items:
                    _deduct_stock_for_sale(conn, it, sign=+1.0)
            for tx in conn.execute("SELECT * FROM transactions WHERE invoice_id = ?", (inv_id,)).fetchall():
                rev = -tx["amount"] if tx["direction"] == "in" else tx["amount"]
                conn.execute("UPDATE accounts SET current_balance = current_balance + ? WHERE id = ?", (rev, tx["account_id"]))
            conn.execute("DELETE FROM transactions WHERE invoice_id = ?", (inv_id,))
            unpaid = inv["total_amount"] - inv["paid_amount"]
            if inv["party_id"] and unpaid != 0 and inv["type"] == "sale":
                conn.execute("UPDATE parties SET balance = balance - ? WHERE id = ?", (unpaid, inv["party_id"]))
        if inv["table_id"]:
            conn.execute("UPDATE restaurant_tables SET status = 'free', current_invoice_id = NULL WHERE current_invoice_id = ?", (inv_id,))
        conn.execute("UPDATE invoices SET status = 'void', notes = ? WHERE id = ?", (f"{inv['notes']} | ابطال: {reason}", inv_id))
        db.log_audit(conn, user, "void_invoice", "invoice", inv_id, f"ابطال فاکتور {inv['invoice_no']} - دلیل: {reason}", {"total": inv["total_amount"]})
    return {"ok": True}

@app.post("/api/invoices/{inv_id}/mark-kitchen-printed")
def mark_kitchen_printed(inv_id: int) -> dict[str, Any]:
    with db.db_session() as conn:
        conn.execute("UPDATE invoice_items SET kitchen_printed = 1 WHERE invoice_id = ?", (inv_id,))
    return {"ok": True}

# ---------------------------------------------------------------------------
# Accounts Management & Internal Transfers (New in v3.0)
# ---------------------------------------------------------------------------
@app.get("/api/accounts")
def list_accounts() -> list[dict[str, Any]]:
    with db.db_session() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM accounts WHERE is_active = 1 ORDER BY is_default DESC, id").fetchall()]

@app.post("/api/accounts")
async def create_account(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    name = str(b.get("name", "")).strip()
    if not name:
        raise HTTPException(400, "نام حساب یا صندوق الزامی است.")
    typ = b.get("type", "bank")
    init_bal = int(b.get("current_balance", 0))
    with db.db_session() as conn:
        try:
            cur = conn.execute("INSERT INTO accounts (name, type, current_balance) VALUES (?, ?, ?)", (name, typ, init_bal))
        except Exception as exc:
            raise HTTPException(400, f"نام حساب تکراری است: {exc}") from exc
        db.log_audit(conn, user, "create_account", "account", cur.lastrowid, f"تعریف حساب {name}")
        return dict(conn.execute("SELECT * FROM accounts WHERE id = ?", (cur.lastrowid,)).fetchone())

@app.post("/api/accounts/transfer")
async def transfer_between_accounts(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    from_id = int(b["from_account_id"])
    to_id = int(b["to_account_id"])
    amount = int(b["amount"])
    note = str(b.get("note", "انتقال وجه داخلی"))
    if from_id == to_id or amount <= 0:
        raise HTTPException(400, "حساب مبدا و مقصد باید متفاوت و مبلغ بزرگ‌تر از صفر باشد.")
    today = today_shamsi_int()
    now = utc_now_iso()
    with db.db_session() as conn:
        src = conn.execute("SELECT name FROM accounts WHERE id = ?", (from_id,)).fetchone()
        dst = conn.execute("SELECT name FROM accounts WHERE id = ?", (to_id,)).fetchone()
        if not src or not dst:
            raise HTTPException(404, "حساب مبدا یا مقصد یافت نشد.")
        conn.execute("UPDATE accounts SET current_balance = current_balance - ? WHERE id = ?", (amount, from_id))
        conn.execute("UPDATE accounts SET current_balance = current_balance + ? WHERE id = ?", (amount, to_id))
        conn.execute(
            "INSERT INTO transactions (account_id, user_id, category, direction, amount, method, shamsi_date, note, created_at) VALUES (?, ?, 'انتقال داخلی', 'out', ?, 'transfer', ?, ?, ?)",
            (from_id, user["id"], amount, today, f"انتقال به {dst['name']} — {note}", now),
        )
        conn.execute(
            "INSERT INTO transactions (account_id, user_id, category, direction, amount, method, shamsi_date, note, created_at) VALUES (?, ?, 'انتقال داخلی', 'in', ?, 'transfer', ?, ?, ?)",
            (to_id, user["id"], amount, today, f"دریافت از {src['name']} — {note}", now),
        )
        db.log_audit(conn, user, "account_transfer", "account", from_id, f"انتقال {amount} ریال از {src['name']} به {dst['name']}")
    return {"ok": True}

# ---------------------------------------------------------------------------
# Comprehensive P&L (Profit & Loss) Statement Report (New in v3.0)
# ---------------------------------------------------------------------------
@app.get("/api/reports/pnl")
def get_pnl_report(from_date: str = "", to_date: str = "", user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    can_profit = bool(user["permissions"].get("can_see_profit", user["role"] == "admin"))
    if not can_profit:
        raise HTTPException(403, "دسترسی به گزارش سود و زیان فقط برای مدیر مجاز است.")
    today = today_shamsi_int()
    f_int = parse_shamsi_to_int(from_date) or ((today // 100) * 100 + 1)
    t_int = parse_shamsi_to_int(to_date) or today

    with db.db_session() as conn:
        sales = conn.execute(
            """SELECT COUNT(*) AS cnt, COALESCE(SUM(subtotal),0) AS gross, COALESCE(SUM(discount_amount),0) AS disc,
                      COALESCE(SUM(total_amount),0) AS net_billed, COALESCE(SUM(profit_amount),0) AS gross_profit
               FROM invoices WHERE type='sale' AND status='finalized' AND shamsi_date BETWEEN ? AND ?""",
            (f_int, t_int),
        ).fetchone()
        returns = conn.execute(
            "SELECT COALESCE(SUM(total_amount),0) AS total, COALESCE(SUM(profit_amount),0) AS profit_impact FROM invoices WHERE type='sale_return' AND status='finalized' AND shamsi_date BETWEEN ? AND ?",
            (f_int, t_int),
        ).fetchone()
        waste = conn.execute(
            "SELECT COALESCE(SUM(ABS(profit_amount)),0) FROM invoices WHERE type='waste' AND status='finalized' AND shamsi_date BETWEEN ? AND ?",
            (f_int, t_int),
        ).fetchone()[0]
        exp_rows = [dict(r) for r in conn.execute(
            """SELECT category, SUM(amount) AS total FROM transactions
               WHERE direction='out' AND category NOT IN ('خرید کالا','مرجوعی فروش','پرداخت به تامین‌کننده','انتقال داخلی','پاس شدن چک')
                 AND shamsi_date BETWEEN ? AND ?
               GROUP BY category ORDER BY total DESC""",
            (f_int, t_int),
        ).fetchall()]
        total_expenses = sum(r["total"] for r in exp_rows)
        pay_methods = [dict(r) for r in conn.execute(
            """SELECT method, SUM(amount) AS total FROM transactions
               WHERE direction='in' AND category != 'انتقال داخلی' AND shamsi_date BETWEEN ? AND ?
               GROUP BY method ORDER BY total DESC""",
            (f_int, t_int),
        ).fetchall()]
        top_products = [dict(r) for r in conn.execute(
            """SELECT ii.product_name, SUM(ii.qty) AS qty, SUM(ii.line_total) AS sales,
                      SUM(ii.line_total - ROUND(ii.cost_price_snapshot * ii.qty)) AS profit
               FROM invoice_items ii JOIN invoices i ON i.id = ii.invoice_id
               WHERE i.type='sale' AND i.status='finalized' AND i.shamsi_date BETWEEN ? AND ?
               GROUP BY ii.product_id ORDER BY sales DESC LIMIT 8""",
            (f_int, t_int),
        ).fetchall()]

    net_sales = sales["gross"] - sales["disc"] - returns["total"]
    gross_profit = sales["gross_profit"] + returns["profit_impact"]
    cogs = max(0, net_sales - gross_profit)
    net_profit = gross_profit - total_expenses - waste
    margin_pct = round((net_profit / net_sales) * 100, 1) if net_sales > 0 else 0.0

    return {
        "from_date_str": format_shamsi_int(f_int),
        "to_date_str": format_shamsi_int(t_int),
        "invoice_count": sales["cnt"],
        "gross_sales": sales["gross"],
        "discounts": sales["disc"],
        "returns": returns["total"],
        "net_sales": net_sales,
        "cogs": cogs,
        "gross_profit": gross_profit,
        "waste_cost": waste,
        "operating_expenses": total_expenses,
        "net_profit": net_profit,
        "net_margin_percent": margin_pct,
        "expenses_by_category": exp_rows,
        "payment_methods": pay_methods,
        "top_products": top_products,
    }

# ---------------------------------------------------------------------------
# Parties, Cheques, Installments, Finance, Shifts, Dashboard, Backups, Hardware & License
# ---------------------------------------------------------------------------
@app.get("/api/parties")
def list_parties(q: str = "", ptype: str = "") -> list[dict[str, Any]]:
    with db.db_session() as conn:
        sql = "SELECT * FROM parties WHERE is_active = 1"
        params: list[Any] = []
        if ptype:
            sql += " AND (type = ? OR type = 'both')"
            params.append(ptype)
        if q.strip():
            norm = normalize_persian(q)
            sql += " AND (search_normalized LIKE ? OR phone LIKE ? OR subscription_code LIKE ?)"
            params.extend([f"%{norm}%", f"%{q.strip()}%", f"%{q.strip()}%"])
        sql += " ORDER BY id DESC LIMIT 300"
        return [dict(r) for r in conn.execute(sql, params).fetchall()]

@app.post("/api/parties")
async def create_party(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    name = str(b.get("name", "")).strip()
    if not name:
        raise HTTPException(400, "نام شخص الزامی است.")
    with db.db_session() as conn:
        cur = conn.execute(
            """INSERT INTO parties (type, name, search_normalized, phone, address, subscription_code, credit_limit, balance, notes, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (b.get("type", "customer"), name, normalize_persian(name), str(b.get("phone", "")).strip(),
             str(b.get("address", "")).strip(), str(b.get("subscription_code", "")).strip(),
             int(b.get("credit_limit", 0)), int(b.get("balance", 0)), str(b.get("notes", "")), utc_now_iso()),
        )
        return dict(conn.execute("SELECT * FROM parties WHERE id = ?", (cur.lastrowid,)).fetchone())

@app.get("/api/parties/{pid}/ledger")
def party_ledger(pid: int) -> dict[str, Any]:
    with db.db_session() as conn:
        party = conn.execute("SELECT * FROM parties WHERE id = ?", (pid,)).fetchone()
        if not party:
            raise HTTPException(404, "شخص یافت نشد.")
        invs = [dict(r) for r in conn.execute("SELECT * FROM invoices WHERE party_id = ? AND status != 'void' ORDER BY id DESC LIMIT 50", (pid,)).fetchall()]
        txs = [dict(r) for r in conn.execute("SELECT * FROM transactions WHERE party_id = ? ORDER BY id DESC LIMIT 50", (pid,)).fetchall()]
        for x in invs:
            x["shamsi_date_str"] = format_shamsi_int(x["shamsi_date"])
        for x in txs:
            x["shamsi_date_str"] = format_shamsi_int(x["shamsi_date"])
    return {"party": dict(party), "invoices": invs, "transactions": txs}

@app.post("/api/parties/{pid}/settle")
async def settle_party(pid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    amount = int(b.get("amount", 0))
    if amount <= 0:
        raise HTTPException(400, "مبلغ باید بزرگ‌تر از صفر باشد.")
    direction = b.get("direction", "in")
    account_id = int(b.get("account_id", 1))
    method = b.get("method", "cash")
    note = str(b.get("note", "تسویه حساب"))
    with db.db_session() as conn:
        delta_acc = amount if direction == "in" else -amount
        delta_party = -amount if direction == "in" else amount
        conn.execute("UPDATE accounts SET current_balance = current_balance + ? WHERE id = ?", (delta_acc, account_id))
        conn.execute("UPDATE parties SET balance = balance + ? WHERE id = ?", (delta_party, pid))
        conn.execute(
            """INSERT INTO transactions (account_id, party_id, user_id, category, direction, amount, method, shamsi_date, note, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (account_id, pid, user["id"], "دریافت از مشتری" if direction == "in" else "پرداخت به تامین‌کننده",
             direction, amount, method, today_shamsi_int(), note, utc_now_iso()),
        )
        db.log_audit(conn, user, "party_settle", "party", pid, f"تسویه {direction} به مبلغ {amount} ریال")
        party = dict(conn.execute("SELECT * FROM parties WHERE id = ?", (pid,)).fetchone())
    return {"ok": True, "party": party}

@app.get("/api/cheques")
def list_cheques() -> list[dict[str, Any]]:
    with db.db_session() as conn:
        rows = conn.execute(
            "SELECT ch.*, p.name AS party_name, p.phone AS party_phone FROM cheques ch LEFT JOIN parties p ON p.id = ch.party_id ORDER BY ch.due_date_shamsi ASC"
        ).fetchall()
        res = []
        for r in rows:
            d = dict(r)
            d["due_date_str"] = format_shamsi_int(d["due_date_shamsi"])
            res.append(d)
        return res

@app.post("/api/cheques")
async def create_cheque(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    due_int = parse_shamsi_to_int(b.get("due_date"))
    if not due_int:
        raise HTTPException(400, "تاریخ سررسید شمسی معتبر نیست (مثال: 1405/11/15).")
    with db.db_session() as conn:
        cur = conn.execute(
            "INSERT INTO cheques (party_id, direction, sayadi_id, bank_name, cheque_number, amount, due_date_shamsi, note, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (b.get("party_id") or None, b.get("direction", "received"), str(b.get("sayadi_id", "")),
             str(b.get("bank_name", "")), str(b.get("cheque_number", "")), int(b["amount"]), due_int, str(b.get("note", "")), utc_now_iso()),
        )
        return dict(conn.execute("SELECT * FROM cheques WHERE id = ?", (cur.lastrowid,)).fetchone())

@app.put("/api/cheques/{cid}/status")
async def update_cheque_status(cid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    new_status = b.get("status", "passed")
    account_id = int(b.get("account_id", 3))
    with db.db_session() as conn:
        ch = conn.execute("SELECT * FROM cheques WHERE id = ?", (cid,)).fetchone()
        if not ch:
            raise HTTPException(404, "چک یافت نشد.")
        if ch["status"] != "passed" and new_status == "passed":
            direction = "in" if ch["direction"] == "received" else "out"
            delta = ch["amount"] if direction == "in" else -ch["amount"]
            conn.execute("UPDATE accounts SET current_balance = current_balance + ? WHERE id = ?", (delta, account_id))
            if ch["party_id"]:
                p_delta = -ch["amount"] if direction == "in" else ch["amount"]
                conn.execute("UPDATE parties SET balance = balance + ? WHERE id = ?", (p_delta, ch["party_id"]))
            conn.execute(
                "INSERT INTO transactions (account_id, party_id, user_id, category, direction, amount, method, shamsi_date, note, created_at) VALUES (?, ?, ?, 'پاس شدن چک', ?, ?, 'cheque', ?, ?, ?)",
                (account_id, ch["party_id"], user["id"], direction, ch["amount"], today_shamsi_int(), f"چک صیادی {ch['sayadi_id']}", utc_now_iso()),
            )
        conn.execute("UPDATE cheques SET status = ? WHERE id = ?", (new_status, cid))
    return {"ok": True}

@app.get("/api/installments")
def list_installments() -> list[dict[str, Any]]:
    with db.db_session() as conn:
        rows = conn.execute(
            "SELECT ins.*, p.name AS party_name, p.phone AS party_phone FROM installments ins JOIN parties p ON p.id = ins.party_id ORDER BY ins.status ASC, ins.due_date_shamsi ASC"
        ).fetchall()
        res = []
        for r in rows:
            d = dict(r)
            d["due_date_str"] = format_shamsi_int(d["due_date_shamsi"])
            res.append(d)
        return res

@app.post("/api/installments/{iid}/pay")
async def pay_installment(iid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    pay_amt = int(b.get("amount", 0))
    late_fee = int(b.get("late_fee", 0))
    account_id = int(b.get("account_id", 1))
    with db.db_session() as conn:
        ins = conn.execute("SELECT * FROM installments WHERE id = ?", (iid,)).fetchone()
        if not ins:
            raise HTTPException(404, "قسط یافت نشد.")
        total_due = ins["amount"] + late_fee
        new_paid = ins["paid_amount"] + pay_amt
        new_status = "paid" if new_paid >= total_due else "partial"
        conn.execute("UPDATE installments SET late_fee=?, paid_amount=?, paid_date_shamsi=?, status=? WHERE id=?", (late_fee, new_paid, today_shamsi_int(), new_status, iid))
        conn.execute("UPDATE accounts SET current_balance = current_balance + ? WHERE id = ?", (pay_amt, account_id))
        conn.execute("UPDATE parties SET balance = balance - ? WHERE id = ?", (pay_amt, ins["party_id"]))
        conn.execute(
            "INSERT INTO transactions (account_id, party_id, user_id, category, direction, amount, method, shamsi_date, note, created_at) VALUES (?, ?, ?, 'دریافت قسط', 'in', ?, ?, ?, ?, ?)",
            (account_id, ins["party_id"], user["id"], pay_amt, b.get("method", "cash"), today_shamsi_int(), ins["note"], utc_now_iso()),
        )
    return {"ok": True}

@app.get("/api/transactions")
def list_transactions(limit: int = 120) -> list[dict[str, Any]]:
    with db.db_session() as conn:
        rows = conn.execute(
            "SELECT t.*, a.name AS account_name, p.name AS party_name FROM transactions t LEFT JOIN accounts a ON a.id = t.account_id LEFT JOIN parties p ON p.id = t.party_id ORDER BY t.id DESC LIMIT ?",
            (min(limit, 500),),
        ).fetchall()
        res = []
        for r in rows:
            d = dict(r)
            d["shamsi_date_str"] = format_shamsi_int(d["shamsi_date"])
            res.append(d)
        return res

@app.post("/api/transactions")
async def create_transaction(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    amount = int(b.get("amount", 0))
    if amount <= 0:
        raise HTTPException(400, "مبلغ معتبر نیست.")
    direction = b.get("direction", "out")
    account_id = int(b.get("account_id", 1))
    with db.db_session() as conn:
        delta = amount if direction == "in" else -amount
        conn.execute("UPDATE accounts SET current_balance = current_balance + ? WHERE id = ?", (delta, account_id))
        cur = conn.execute(
            "INSERT INTO transactions (account_id, party_id, user_id, category, direction, amount, method, shamsi_date, note, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (account_id, b.get("party_id") or None, user["id"], str(b.get("category", "هزینه جاری")),
             direction, amount, b.get("method", "cash"), today_shamsi_int(), str(b.get("note", "")), utc_now_iso()),
        )
        db.log_audit(conn, user, "transaction", "transaction", cur.lastrowid, f"{b.get('category')} به مبلغ {amount}")
    return {"ok": True, "id": cur.lastrowid}

@app.get("/api/shifts")
def list_shifts() -> list[dict[str, Any]]:
    with db.db_session() as conn:
        rows = conn.execute("SELECT * FROM shifts ORDER BY id DESC LIMIT 40").fetchall()
        res = []
        for r in rows:
            d = dict(r)
            d["shamsi_date_str"] = format_shamsi_int(d["shamsi_date"])
            res.append(d)
        return res

@app.post("/api/shifts/open")
async def open_shift(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    opening_cash = int(b.get("opening_cash", 0))
    with db.db_session() as conn:
        if conn.execute("SELECT id FROM shifts WHERE status = 'open'").fetchone():
            raise HTTPException(400, "یک شیفت باز وجود دارد؛ ابتدا شیفت فعلی را ببندید.")
        cur = conn.execute(
            "INSERT INTO shifts (user_id, username, opened_at, shamsi_date, opening_cash, expected_cash) VALUES (?, ?, ?, ?, ?, ?)",
            (user["id"], user["full_name"], utc_now_iso(), today_shamsi_int(), opening_cash, opening_cash),
        )
        return dict(conn.execute("SELECT * FROM shifts WHERE id = ?", (cur.lastrowid,)).fetchone())

@app.post("/api/shifts/close")
async def close_shift(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    b = await request.json()
    actual_cash = int(b.get("actual_cash", 0))
    notes = str(b.get("notes", ""))
    with db.db_session() as conn:
        sh = conn.execute("SELECT * FROM shifts WHERE status = 'open' ORDER BY id DESC LIMIT 1").fetchone()
        if not sh:
            raise HTTPException(400, "هیچ شیفت بازی برای بستن وجود ندارد.")
        cash_in = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE shift_id=? AND method='cash' AND direction='in'", (sh["id"],)).fetchone()[0]
        cash_out = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE shift_id=? AND method='cash' AND direction='out'", (sh["id"],)).fetchone()[0]
        pos_total = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE shift_id=? AND method='pos' AND direction='in'", (sh["id"],)).fetchone()[0]
        expected_cash = sh["opening_cash"] + cash_in - cash_out
        discrepancy = actual_cash - expected_cash
        conn.execute("UPDATE shifts SET closed_at=?, expected_cash=?, actual_cash=?, pos_total=?, discrepancy=?, notes=?, status='closed' WHERE id=?",
                     (utc_now_iso(), expected_cash, actual_cash, pos_total, discrepancy, notes, sh["id"]))
        db.log_audit(conn, user, "close_shift", "shift", sh["id"], f"بستن شیفت - مغایرت صندوق: {discrepancy} ریال")
        return dict(conn.execute("SELECT * FROM shifts WHERE id = ?", (sh["id"],)).fetchone())

@app.get("/api/dashboard")
def get_dashboard(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    can_profit = bool(user["permissions"].get("can_see_profit", user["role"] == "admin"))
    today = today_shamsi_int()
    month_start = (today // 100) * 100 + 1
    soon_expiry = add_days_shamsi(today, 30)
    soon_cheque = add_days_shamsi(today, 7)

    with db.db_session() as conn:
        today_sale = conn.execute("SELECT COUNT(*) AS cnt, COALESCE(SUM(total_amount),0) AS total, COALESCE(SUM(profit_amount),0) AS profit FROM invoices WHERE type='sale' AND status='finalized' AND shamsi_date=?", (today,)).fetchone()
        month_sale = conn.execute("SELECT COALESCE(SUM(total_amount),0) AS total, COALESCE(SUM(profit_amount),0) AS profit FROM invoices WHERE type='sale' AND status='finalized' AND shamsi_date>=?", (month_start,)).fetchone()
        today_expense = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE direction='out' AND category NOT IN ('خرید کالا','مرجوعی فروش','پرداخت به تامین‌کننده','انتقال داخلی') AND shamsi_date=?", (today,)).fetchone()[0]
        today_cash = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE direction='in' AND method='cash' AND shamsi_date=?", (today,)).fetchone()[0]
        today_pos = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE direction='in' AND method='pos' AND shamsi_date=?", (today,)).fetchone()[0]
        total_receivables = conn.execute("SELECT COALESCE(SUM(balance),0) FROM parties WHERE balance > 0 AND is_active = 1").fetchone()[0]
        total_payables = conn.execute("SELECT COALESCE(SUM(-balance),0) FROM parties WHERE balance < 0 AND is_active = 1").fetchone()[0]
        proforma_count = conn.execute("SELECT COUNT(*) FROM invoices WHERE status='proforma'").fetchone()[0]
        product_count = conn.execute("SELECT COUNT(*) FROM products WHERE is_active=1").fetchone()[0]
        low_stock = [dict(r) for r in conn.execute("SELECT id, name, stock_qty, min_stock_alert, base_unit FROM products WHERE is_active=1 AND product_type IN ('goods','ingredient','recipe') AND stock_qty <= min_stock_alert ORDER BY stock_qty ASC LIMIT 12").fetchall()]
        expiring = [dict(r) for r in conn.execute(
            "SELECT b.id, p.name, b.batch_or_serial, b.expiry_date_shamsi, b.qty_remaining FROM inventory_batches b JOIN products p ON p.id = b.product_id WHERE b.qty_remaining > 0 AND b.expiry_date_shamsi IS NOT NULL AND b.expiry_date_shamsi <= ? ORDER BY b.expiry_date_shamsi ASC LIMIT 12",
            (soon_expiry,),
        ).fetchall()]
        for e in expiring:
            e["expiry_str"] = format_shamsi_int(e["expiry_date_shamsi"])
        due_cheques = [dict(r) for r in conn.execute(
            "SELECT ch.id, ch.direction, ch.amount, ch.due_date_shamsi, ch.bank_name, p.name AS party_name FROM cheques ch LEFT JOIN parties p ON p.id = ch.party_id WHERE ch.status='pending' AND ch.due_date_shamsi <= ? ORDER BY ch.due_date_shamsi ASC LIMIT 10",
            (soon_cheque,),
        ).fetchall()]
        for c in due_cheques:
            c["due_date_str"] = format_shamsi_int(c["due_date_shamsi"])
        cutoff_45 = add_days_shamsi(today, -45)
        dead_stock = [dict(r) for r in conn.execute(
            """SELECT p.id, p.name, p.stock_qty, p.sell_price FROM products p
               WHERE p.is_active=1 AND p.product_type='goods' AND p.stock_qty > 0
                 AND p.id NOT IN (SELECT DISTINCT ii.product_id FROM invoice_items ii JOIN invoices i ON i.id = ii.invoice_id WHERE i.type='sale' AND i.status='finalized' AND i.shamsi_date >= ?)
               ORDER BY (p.stock_qty * p.sell_price) DESC LIMIT 8""",
            (cutoff_45,),
        ).fetchall()]
        hourly = [dict(r) for r in conn.execute("SELECT hour_of_day AS hour, COALESCE(SUM(total_amount),0) AS total, COUNT(*) AS cnt FROM invoices WHERE type='sale' AND status='finalized' AND shamsi_date >= ? GROUP BY hour_of_day ORDER BY hour_of_day", (month_start,)).fetchall()]
        accounts = [dict(r) for r in conn.execute("SELECT * FROM accounts WHERE is_active = 1").fetchall()]

    return {
        "today_sales_count": today_sale["cnt"], "today_sales_total": today_sale["total"],
        "today_profit": today_sale["profit"] if can_profit else None,
        "today_cash": today_cash, "today_pos": today_pos, "today_expense": today_expense,
        "month_sales_total": month_sale["total"], "month_profit": month_sale["profit"] if can_profit else None,
        "total_receivables": total_receivables, "total_payables": total_payables,
        "proforma_count": proforma_count, "product_count": product_count,
        "low_stock": low_stock, "expiring_batches": expiring, "due_cheques": due_cheques,
        "dead_stock": dead_stock, "hourly_sales": hourly, "accounts": accounts,
    }

@app.get("/api/audit-logs")
def get_audit_logs(user: dict[str, Any] = Depends(get_current_user)) -> list[dict[str, Any]]:
    if user["role"] != "admin":
        raise HTTPException(403, "مشاهده گزارش وقایع فقط برای مدیر مجاز است.")
    with db.db_session() as conn:
        rows = conn.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT 150").fetchall()
        res = []
        for r in rows:
            d = dict(r)
            d["shamsi_date_str"] = format_shamsi_int(d["shamsi_date"])
            res.append(d)
        return res

@app.get("/api/reports/export-excel")
def export_sales_excel(user: dict[str, Any] = Depends(get_current_user)) -> Response:
    can_profit = bool(user["permissions"].get("can_see_profit", user["role"] == "admin"))
    with db.db_session() as conn:
        settings = _get_settings_dict(conn)
        div = 10 if settings.get("currency_display") == "toman" else 1
        unit = "تومان" if div == 10 else "ریال"
        rows = conn.execute("SELECT i.*, p.name AS party_name FROM invoices i LEFT JOIN parties p ON p.id = i.party_id WHERE i.status = 'finalized' ORDER BY i.id DESC LIMIT 1000").fetchall()
    headers = ["شماره فاکتور", "تاریخ", "نوع", "طرف حساب", "ماشین / پروژه", f"کرایه حمل ({unit})", f"جمع کل ({unit})", f"پرداختی ({unit})"]
    if can_profit:
        headers.append(f"سود واقعی ({unit})")
    data = []
    for r in rows:
        meta = " / ".join(x for x in [r["vehicle_type"], r["project_or_contract"]] if x)
        row_v = [r["invoice_no"], format_shamsi_int(r["shamsi_date"]), r["type"], r["party_name"] or "گذری", meta,
                 int(r["freight_cost"] // div), int(r["total_amount"] // div), int(r["paid_amount"] // div)]
        if can_profit:
            row_v.append(int(r["profit_amount"] // div))
        data.append(row_v)
    blob = excel_io.export_rows_xlsx("گزارش فاکتورها", headers, data)
    ext = "xlsx" if excel_io.HAS_OPENPYXL else "csv"
    return Response(
        content=blob,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" if ext == "xlsx" else "text/csv",
        headers={"Content-Disposition": f'attachment; filename="sales_report_{today_shamsi_int()}.{ext}"'},
    )

@app.get("/api/users")
def list_users(user: dict[str, Any] = Depends(get_current_user)) -> list[dict[str, Any]]:
    if user["role"] != "admin":
        raise HTTPException(403, "فقط مدیر دسترسی دارد.")
    with db.db_session() as conn:
        return [_row_to_user(r) for r in conn.execute("SELECT * FROM users ORDER BY id").fetchall()]

@app.post("/api/users")
async def create_user(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    require_write_license()
    if user["role"] != "admin":
        raise HTTPException(403, "فقط مدیر می‌تواند کاربر جدید تعریف کند.")
    b = await request.json()
    with db.db_session() as conn:
        try:
            cur = conn.execute(
                "INSERT INTO users (username, full_name, password_hash, role, permissions_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (b["username"].strip(), b["full_name"].strip(), db.hash_password(b["password"]), b.get("role", "cashier"), json.dumps(b.get("permissions", {})), utc_now_iso()),
            )
            row = conn.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
        except Exception as exc:
            raise HTTPException(400, f"خطا در ثبت کاربر: {exc}") from exc
    return _row_to_user(row)

@app.get("/api/backup/list")
def list_backups() -> list[dict[str, Any]]:
    db.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(db.BACKUP_DIR.glob("*.db.zip"), key=lambda p: p.stat().st_mtime, reverse=True)
    return [{"filename": f.name, "size_kb": round(f.stat().st_size / 1024, 1)} for f in files[:25]]

@app.post("/api/backup/create")
def trigger_backup(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    p = db.create_safe_backup(prefix="manual")
    return {"ok": True, "filename": p.name, "size_kb": round(p.stat().st_size / 1024, 1)}

@app.get("/api/backup/download/{filename}")
def download_backup(filename: str) -> FileResponse:
    target = db.BACKUP_DIR / Path(filename).name
    if not target.exists():
        raise HTTPException(404, "فایل بکاپ یافت نشد.")
    return FileResponse(str(target), filename=target.name, media_type="application/zip")

@app.post("/api/backup/restore")
async def restore_backup(file: UploadFile = File(...), user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    if user["role"] != "admin":
        raise HTTPException(403, "بازیابی بکاپ فقط برای مدیر مجاز است.")
    try:
        db.restore_backup_zip(await file.read())
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"ok": True, "message": "بکاپ با موفقیت بازیابی شد. صفحه را رفرش کنید."}

@app.get("/api/hardware/discover")
def discover_hardware() -> dict[str, Any]:
    return {"printers": hardware.list_system_printers(), "serial_ports": hardware.list_serial_ports(), "lan_ip": hardware.get_local_lan_ip(), "config": hardware.load_config()}

@app.put("/api/hardware/config")
async def save_hw_config(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    b = await request.json()
    cfg = hardware.load_config()
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(cfg.get(k), dict):
            cfg[k].update(v)
        else:
            cfg[k] = v
    hardware.save_config(cfg)
    return {"ok": True, "config": cfg}

@app.post("/api/hardware/drawer-kick")
def api_drawer_kick() -> dict[str, Any]:
    try:
        return hardware.kick_cash_drawer()
    except Exception as exc:
        raise HTTPException(400, f"خطا در باز کردن کشوی پول: {exc}") from exc

@app.post("/api/hardware/pos-pay")
async def api_pos_pay(request: Request) -> dict[str, Any]:
    b = await request.json()
    try:
        return hardware.send_amount_to_pos(int(b["amount_rial"]), str(b.get("invoice_no", "")))
    except Exception as exc:
        raise HTTPException(400, f"خطا در ارتباط با دستگاه کارتخوان: {exc}") from exc

@app.post("/api/hardware/print-label")
async def api_print_label(request: Request) -> dict[str, Any]:
    b = await request.json()
    try:
        return hardware.print_raw_label(str(b.get("product_name", "")), str(b.get("barcode", "")), str(b.get("price_text", "")), int(b.get("copies", 1)))
    except Exception as exc:
        raise HTTPException(400, f"خطا در چاپ لیبل: {exc}") from exc

@app.get("/api/hardware/caller-id/lookup")
def caller_id_lookup(phone: str) -> dict[str, Any]:
    clean = "".join(c for c in normalize_persian(phone) if c.isdigit())
    if not clean:
        return {"found": False}
    with db.db_session() as conn:
        party = conn.execute("SELECT * FROM parties WHERE phone LIKE ? LIMIT 1", (f"%{clean[-8:]}%",)).fetchone()
        if not party:
            return {"found": False, "phone": clean}
        last_inv = conn.execute("SELECT invoice_no, total_amount, shamsi_date FROM invoices WHERE party_id=? ORDER BY id DESC LIMIT 1", (party["id"],)).fetchone()
        return {
            "found": True, "party": dict(party),
            "last_invoice": {"invoice_no": last_inv["invoice_no"], "total_amount": last_inv["total_amount"], "shamsi_date": format_shamsi_int(last_inv["shamsi_date"])} if last_inv else None,
        }

@app.get("/api/license")
def api_license_status() -> dict[str, Any]:
    return license_manager.get_license_status()

@app.post("/api/license/activate")
async def api_activate_license(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    b = await request.json()
    lic_text = str(b.get("license_text", "")).strip()
    if not lic_text:
        raise HTTPException(400, "متن یا فایل لایسنس خالی است.")
    try:
        status = license_manager.install_license(lic_text)
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc
    with db.db_session() as conn:
        db.log_audit(conn, user, "activate_license", "license", None, f"فعال‌سازی لایسنس برای {status.get('customer')}")
    return {"ok": True, "license": status}
