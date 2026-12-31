"""Smart Excel (.xlsx) & CSV import/export for Products, Invoices & Reports."""
from __future__ import annotations
import csv
import io
from typing import Any

from .shamsi import normalize_persian, format_shamsi_int

try:
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

COLUMN_ALIASES = {
    "name": ["name", "نام", "نام کالا", "عنوان", "کالا", "product", "title"],
    "barcode": ["barcode", "بارکد", "کد کالا", "کد", "sku", "code"],
    "category": ["category", "دسته", "دسته‌بندی", "گروه", "گروه کالا"],
    "base_unit": ["unit", "واحد", "واحد شمارش"],
    "buy_price": ["buy", "buy_price", "قیمت خرید", "خرید", "فی خرید", "بهای تمام شده"],
    "sell_price": ["sell", "sell_price", "قیمت فروش", "فروش", "فی فروش", "قیمت"],
    "stock_qty": ["stock", "qty", "stock_qty", "موجودی", "تعداد", "مقدار"],
}

def _match_header(header_text: str) -> str | None:
    norm = normalize_persian(header_text)
    for field, aliases in COLUMN_ALIASES.items():
        for a in aliases:
            if norm == normalize_persian(a) or normalize_persian(a) in norm:
                return field
    return None

def parse_products_file(file_bytes: bytes, filename: str, price_unit: str = "toman") -> list[dict[str, Any]]:
    """Parse an uploaded .xlsx or .csv file into normalized product dictionaries."""
    multiplier = 10 if price_unit == "toman" else 1
    rows: list[list[Any]] = []
    if filename.lower().endswith(".xlsx"):
        if not HAS_OPENPYXL:
            raise RuntimeError("برای خواندن فایل اکسل (.xlsx)، پکیج openpyxl لازم است.")
        wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
        ws = wb.active
        for row in ws.iter_rows(values_only=True):
            if any(c is not None and str(c).strip() != "" for c in row):
                rows.append(list(row))
    else:
        text = file_bytes.decode("utf-8-sig", errors="ignore")
        reader = csv.reader(io.StringIO(text))
        rows = [r for r in reader if any(str(c).strip() for c in r)]

    if len(rows) < 2:
        raise ValueError("فایل خالی است یا ردیف داده ندارد.")

    headers = [str(h or "").strip() for h in rows[0]]
    col_map: dict[int, str] = {}
    for idx, h in enumerate(headers):
        matched = _match_header(h)
        if matched and matched not in col_map.values():
            col_map[idx] = matched

    if "name" not in col_map.values():
        raise ValueError("ستون «نام کالا» در ردیف اول فایل پیدا نشد. لطفاً عنوان ستون را بررسی کنید.")

    parsed: list[dict[str, Any]] = []
    for r in rows[1:]:
        item: dict[str, Any] = {
            "name": "",
            "barcode": "",
            "category": "عمومی",
            "base_unit": "عدد",
            "buy_price": 0,
            "sell_price": 0,
            "stock_qty": 0.0,
        }
        for idx, field in col_map.items():
            if idx >= len(r) or r[idx] is None:
                continue
            val = str(r[idx]).strip()
            if field in ("buy_price", "sell_price"):
                clean_num = "".join(c for c in normalize_persian(val) if c.isdigit() or c == ".")
                item[field] = int(float(clean_num or 0) * multiplier)
            elif field == "stock_qty":
                clean_num = "".join(c for c in normalize_persian(val) if c.isdigit() or c == "." or c == "-")
                item[field] = float(clean_num or 0)
            else:
                item[field] = val
        if item["name"]:
            parsed.append(item)
    return parsed

def export_rows_xlsx(sheet_title: str, headers: list[str], data_rows: list[list[Any]]) -> bytes:
    """Export styled RTL Persian Excel workbook (.xlsx)."""
    if not HAS_OPENPYXL:
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(headers)
        w.writerows(data_rows)
        return buf.getvalue().encode("utf-8-sig")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_title[:30]
    ws.views.sheetView[0].rightToLeft = True

    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    zebra_fill = PatternFill("solid", fgColor="F8FAFC")

    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 26

    for r_idx, row in enumerate(data_rows, start=2):
        ws.append(row)
        for c_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=r_idx, column=c_idx)
            if r_idx % 2 == 0:
                cell.fill = zebra_fill
            cell.alignment = Alignment(horizontal="right", vertical="center")
            if isinstance(cell.value, int) and abs(cell.value) >= 1000:
                cell.number_format = "#,##0"

    for col in ws.columns:
        max_len = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 5, 14), 42)
    ws.freeze_panes = "A2"

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()
