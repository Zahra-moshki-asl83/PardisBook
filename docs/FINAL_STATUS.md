# Final verification status

- Source structure and Python syntax: checked locally.
- Database-level unique ISBN constraint: added in migration 0003; existing duplicates cause an explicit migration failure rather than silent deletion.
- Django test suite: included but NOT run here (Django unavailable in inspection environment).
- Live PostgreSQL connection, migration application, pg_dump and full restore: NOT verified; require access to the owner's local database.
- Original HTML, CSS and logo: retained from the enhanced version.

## Local verification (Windows)
Create `.env` from `.env.example` with your own local values. Back up the existing database before migration, then run `RUN_FINAL_WINDOWS.bat`. If migration 0003 reports duplicate ISBNs, resolve the existing records rather than deleting them automatically. Verify backup restore on a separate empty test database. Never commit `.env` or backup files.
