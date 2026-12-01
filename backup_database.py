"""Run on the computer with PostgreSQL tools and configured .env: python backup_database.py"""
import os
import subprocess
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
name = os.environ.get("DB_NAME", "library_db")
folder = ROOT / "backups"
folder.mkdir(exist_ok=True)
out = folder / f"{name}_{datetime.now():%Y%m%d_%H%M%S}.dump"
env = os.environ.copy()
env["PGPASSWORD"] = os.environ.get("DB_PASSWORD", "")
args = ["pg_dump", "--format=custom", "--no-password", "--host", os.environ.get("DB_HOST", "127.0.0.1"), "--port", os.environ.get("DB_PORT", "5432"), "--username", os.environ.get("DB_USER", "postgres"), "--dbname", name, "--file", str(out)]
try:
    subprocess.run(args, env=env, check=True)
    if not out.is_file() or out.stat().st_size == 0:
        raise RuntimeError("Backup file is empty")
    subprocess.run(["pg_restore", "--list", str(out)], check=True, stdout=subprocess.DEVNULL)
except (OSError, subprocess.CalledProcessError, RuntimeError) as exc:
    out.unlink(missing_ok=True)
    raise SystemExit(f"Backup failed: {exc}")
print(f"Backup archive created and readable: {out}")
print("Note: full restore must still be tested on a separate temporary database.")
