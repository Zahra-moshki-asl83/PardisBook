@echo off
setlocal
cd /d "%~dp0"
python -m pip install -r requirements.txt || goto fail
python manage.py check || goto fail
python manage.py makemigrations --check --dry-run || goto fail
python manage.py migrate || goto fail
python verify_project.py || goto fail
python manage.py test || goto fail
python backup_database.py || goto fail
echo Checks completed. Restore the backup to a SEPARATE EMPTY database using restore_database.py.
pause
exit /b 0
:fail
echo Verification stopped: fix the error shown above. No success is claimed.
pause
exit /b 1
