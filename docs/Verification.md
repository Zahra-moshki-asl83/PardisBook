# Verification status and local checklist

Static Python syntax was checked in the packaging environment. PostgreSQL and Django runtime integration were NOT verified here. No real database dump was created.

On your machine (with the existing .env, PostgreSQL and dependencies installed):

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py showmigrations
python manage.py test
python manage.py runserver
python backup_database.py
```

Test member registration, login, book search, loan request, librarian approval, inventory decrease, return, inventory increase, renewal and fine. For a complete backup check, restore the dump to a NEW disposable database and inspect records. Never restore over your current database. Keep .env and backup files private.
