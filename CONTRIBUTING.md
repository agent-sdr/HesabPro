# راهنمای مشارکت در حساب‌پرو (Contributing)

از مشارکت شما در بهبود **حساب‌پرو** استقبال می‌کنیم!

## راه‌اندازی محیط توسعه
```bash
git clone https://github.com/agent-sdr/HesabPro.git
cd HesabPro
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py --browser
```

## نکات مهم قبل از ارسال Pull Request
1. هرگز پوشه‌های `.venv/`، دیتابیس `data/store.db`، فایل‌های بکاپ و کلیدهای داخل `license_admin/keys/` را Commit نکنید.
2. فایل‌های متنی را با انکودینگ UTF-8 ذخیره کنید.
3. تغییرات را روی یک دیتابیس خام (پس از حذف موقت `data/store.db`) تست کنید.
