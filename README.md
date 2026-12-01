# PardisBook — پروژه مدیریت کتابخانه

این نسخه بر پایه پروژه ارسالی توسعه یافته و طراحی قبلی را حفظ می‌کند. ویژگی‌های اضافه‌شده: درخواست امانت، تأیید/رد کتابدار، ثبت بازگشت، تمدید، جریمه و محدودیت موجودی.

## راه‌اندازی در PyCharm / Windows
1. محیط مجازی بسازید: `python -m venv .venv` و آن را فعال کنید.
2. `pip install -r requirements.txt`
3. `.env.example` را با نام `.env` کپی و مشخصات PostgreSQL خود را وارد کنید. کلید SECRET_KEY جدید بسازید.
4. دیتابیس تعیین‌شده در DB_NAME را در PostgreSQL ایجاد کنید.
5. `python manage.py check`
6. `python manage.py migrate`
7. `python manage.py createsuperuser`
8. `python manage.py runserver`

کاربر معمولی از مسیر `/accounts/register/` ثبت‌نام می‌کند. کتابدار باید توسط مدیر سیستم `is_staff=True` بگیرد؛ ثبت‌نام عمومی هیچ‌وقت دسترسی کتابدار نمی‌دهد. کتابدار از `/loans/manage/` و عضو از `/loans/` استفاده می‌کند.

**توجه:** پیش از افزودن محدودیت موجودی، اگر داده قدیمی دارید بررسی کنید که `available_copies <= total_copies` باشد. از دیتابیس فعلی بکاپ بگیرید. فایل `.env`، رمزها و دیتابیس خصوصی در ZIP قرار نگرفته‌اند. مدل Book اصلی حذف نشده و migration افزایشی نوشته شده است.

**وضعیت آزمون:** تمام فایل‌های Python از نظر syntax بررسی شده‌اند؛ اجرای تست‌های Django و اتصال واقعی PostgreSQL در محیط ساخت خروجی ممکن نبود، بنابراین `check`، `migrate` و تست دستی فرایند امانت را روی سیستم خود اجرا کنید.

## Backup and verification
Run `python backup_database.py` locally after setting `.env` and installing PostgreSQL command-line tools (`pg_dump`, `pg_restore`). The archive is saved to the gitignored `backups/` directory. See `docs/Verification.md` for checks and restore precautions. No actual user database is included.


## Final verification
See `docs/FINAL_VERIFICATION.md`. Run `python verify_project.py`, `python manage.py test`, then `python backup_database.py` on the computer connected to PostgreSQL.

## Final connection, tests and actual backup (Windows)
Create `.env` from `.env.example` and set the actual local PostgreSQL credentials (do not share this file). Ensure PostgreSQL is running and the named database already exists. Double-click `RUN_CHECKS_WINDOWS.bat` from a Windows machine with Python, PostgreSQL command-line tools (`pg_dump`, `pg_restore`) on PATH. It installs requirements, checks the live connection, applies migrations, verifies schema, runs Django tests and only then creates a real backup in `backups/`. Stop on any error. No actual laptop database or backup is included in the distributed ZIP.

To test restore, first create a **separate empty** database, then run `python restore_database.py backups/NAME.dump --target-db library_restore_test`. This command refuses to target the application database. Backups contain potentially private user data: keep them local and do not upload to public GitHub.


See `docs/FINAL_STATUS.md` for verified and unverified checks and the ISBN migration note.
