"""Restore a .dump to an EXISTING, EMPTY, separate PostgreSQL database.
Usage: python restore_database.py path/to/backup.dump --target-db library_restore_test
Never restores into the configured production database.
"""
import argparse
import os
import subprocess
from pathlib import Path
from dotenv import load_dotenv
ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / '.env')
p = argparse.ArgumentParser()
p.add_argument('archive', type=Path)
p.add_argument('--target-db', required=True)
a = p.parse_args()
source = os.getenv('DB_NAME', 'library_db')
if not a.archive.is_file() or a.archive.stat().st_size == 0:
    p.error('Backup file missing or empty')
if a.target_db.strip().lower() == source.strip().lower():
    p.error('Refusing to overwrite the application database. Use a separate empty test database.')
env = os.environ.copy()
env['PGPASSWORD'] = os.getenv('DB_PASSWORD', '')
base = ['--no-password', '--host', os.getenv('DB_HOST', '127.0.0.1'), '--port', os.getenv('DB_PORT', '5432'), '--username', os.getenv('DB_USER', 'postgres')]
subprocess.run(['pg_restore', '--list', str(a.archive)], check=True, env=env, stdout=subprocess.DEVNULL)
print('Restoring to separate database:', a.target_db)
subprocess.run(['pg_restore', *base, '--exit-on-error', '--no-owner', '--no-acl', '--dbname', a.target_db, str(a.archive)], check=True, env=env)
print('Restore completed. Verify the restored tables and rows before relying on this backup.')
