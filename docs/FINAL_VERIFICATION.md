# Final verification / بررسی نهایی

این نسخه فرانت قبلی را حفظ می‌کند و تست‌های گردش امانت و موجودی را اضافه می‌کند. اتصال واقعی PostgreSQL و وجود بکاپ فقط روی رایانه متصل به دیتابیس قابل تأیید است.

1. Create `.env` from `.env.example` and fill credentials locally. Never upload `.env`.
2. `pip install -r requirements.txt`
3. `python manage.py migrate`
4. `python verify_project.py`
5. `python manage.py test`
6. `python manage.py runserver` and manually inspect home, book list/detail, member login, member loans and staff loan management.
7. `python backup_database.py` (requires `pg_dump` and `pg_restore` on PATH). The resulting private `.dump` stays in `backups/` and is gitignored.
8. For actual restore verification, create a **separate empty test database** and restore there using pg_restore. Never restore into the live database without a separate backup.

Do not describe database connection, full browser rendering, tests, backup or restoration as passed unless their commands really succeed on the target computer. A source ZIP is not a PostgreSQL data backup.
