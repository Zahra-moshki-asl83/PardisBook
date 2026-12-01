"""Non-destructive connection and configuration test: python check_connection.py"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pardisbook.settings')
import django
django.setup()
from django.conf import settings
from django.db import connection
from django.core.management import call_command
if connection.vendor != 'postgresql':
    raise SystemExit('ERROR: database engine is not PostgreSQL')
if not os.getenv('DB_PASSWORD'):
    raise SystemExit('ERROR: DB_PASSWORD is not configured in .env')
with connection.cursor() as cursor:
    cursor.execute('SELECT current_database(), current_user, current_schema()')
    db, user, schema = cursor.fetchone()
print('CONNECTED: PostgreSQL; database:', db, '; user:', user, '; schema:', schema)
call_command('check')
print('Django system checks passed. Run verify_project.py to check migrations.')
