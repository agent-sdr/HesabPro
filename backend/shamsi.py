"""Pure-Python Jalali (Shamsi) calendar, Persian text normalizer & currency helpers."""
from __future__ import annotations
import datetime
import re

PERSIAN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
ARABIC_TO_PERSIAN = str.maketrans({
    "ي": "ی", "ى": "ی", "ئ": "ی",
    "ك": "ک", "ة": "ه", "ؤ": "و",
    "أ": "ا", "إ": "ا", "آ": "ا",
    "\u200c": " ", "\u200f": "", "\u200e": "",
})

JALALI_MONTHS = [
    "", "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"
]

def gregorian_to_jalali(gy: int, gm: int, gd: int) -> tuple[int, int, int]:
    """Convert Gregorian date (gy, gm, gd) to Jalali (jy, jm, jd)."""
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = (
        355666
        + (365 * gy)
        + ((gy2 + 3) // 4)
        - ((gy2 + 99) // 100)
        + ((gy2 + 399) // 400)
        + gd
        + g_d_m[gm - 1]
    )
    jy = -1595 + (33 * (days // 12053))
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + (days // 31)
        jd = 1 + (days % 31)
    else:
        jm = 7 + ((days - 186) // 30)
        jd = 1 + ((days - 186) % 30)
    return jy, jm, jd

def jalali_to_gregorian(jy: int, jm: int, jd: int) -> tuple[int, int, int]:
    """Convert Jalali date (jy, jm, jd) to Gregorian (gy, gm, gd)."""
    jy += 1595
    days = -355668 + (365 * jy) + ((jy // 33) * 8) + (((jy % 33) + 3) // 4) + jd
    if jm < 7:
        days += (jm - 1) * 31
    else:
        days += ((jm - 7) * 30) + 186
    gy = 400 * (days // 146097)
    days %= 146097
    if days > 36524:
        days -= 1
        gy += 100 * (days // 36524)
        days %= 36524
        if days >= 365:
            days += 1
    gy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        gy += (days - 1) // 365
        days = (days - 1) % 365
    gd = days + 1
    sal_a = [0, 31, 29 if ((gy % 4 == 0 and gy % 100 != 0) or (gy % 400 == 0)) else 28,
             31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    gm = 0
    for gm in range(1, 13):
        if gd <= sal_a[gm]:
            break
        gd -= sal_a[gm]
    return gy, gm, gd

def today_shamsi_int() -> int:
    """Return today's Shamsi date as YYYYMMDD integer (e.g. 14051007)."""
    now = datetime.datetime.now()
    jy, jm, jd = gregorian_to_jalali(now.year, now.month, now.day)
    return jy * 10000 + jm * 100 + jd

def today_shamsi_str() -> str:
    """Return today's Shamsi date formatted as YYYY/MM/DD."""
    d = today_shamsi_int()
    return f"{d // 10000:04d}/{(d % 10000) // 100:02d}/{d % 100:02d}"

def format_shamsi_int(d: int | None) -> str:
    if not d:
        return "-"
    return f"{d // 10000:04d}/{(d % 10000) // 100:02d}/{d % 100:02d}"

def parse_shamsi_to_int(val: str | int | None) -> int | None:
    if val is None or val == "":
        return None
    if isinstance(val, int):
        return val
    clean = str(val).translate(PERSIAN_DIGITS)
    digits = re.sub(r"[^0-9]", "", clean)
    if len(digits) == 8:
        return int(digits)
    parts = [p for p in re.split(r"[/\-.]", clean) if p.isdigit()]
    if len(parts) == 3:
        y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
        return y * 10000 + m * 100 + d
    return None

def add_days_shamsi(shamsi_int: int, delta_days: int) -> int:
    jy, jm, jd = shamsi_int // 10000, (shamsi_int % 10000) // 100, shamsi_int % 100
    gy, gm, gd = jalali_to_gregorian(jy, jm, jd)
    dt = datetime.date(gy, gm, gd) + datetime.timedelta(days=delta_days)
    njy, njm, njd = gregorian_to_jalali(dt.year, dt.month, dt.day)
    return njy * 10000 + njm * 100 + njd

def normalize_persian(text: str | None) -> str:
    """Normalize Persian/Arabic letters, digits and whitespace for fast fuzzy search."""
    if not text:
        return ""
    s = str(text).strip().lower()
    s = s.translate(PERSIAN_DIGITS).translate(ARABIC_TO_PERSIAN)
    s = re.sub(r"\s+", " ", s)
    return s

def utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
