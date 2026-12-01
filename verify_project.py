"""Run on the machine hosting the configured PostgreSQL database: python verify_project.py"""
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pardisbook.settings")
import django
django.setup()
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

print("Checking Django configuration...")
call_command("check")
print("Checking PostgreSQL connection...")
with connection.cursor() as cursor:
    cursor.execute("SELECT current_database(), version()")
    name, version = cursor.fetchone()
    if connection.vendor != "postgresql":
        raise RuntimeError("The configured database is not PostgreSQL")
    print("Connected to database:", name)
    print("Database engine:", version.splitlines()[0])
executor = MigrationExecutor(connection)
pending = executor.migration_plan(executor.loader.graph.leaf_nodes())
if pending:
    print("Pending migrations:", [(m.app_label, m.name) for m, _ in pending])
    raise SystemExit("Apply migrations before delivery: python manage.py migrate")
print("All migrations applied. Checking model drift...")
call_command("makemigrations", check=True, dry_run=True)
print("Database and model checks passed. Run: python manage.py test")
