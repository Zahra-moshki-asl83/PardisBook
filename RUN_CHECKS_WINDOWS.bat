@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt || goto fail
python check_connection.py || goto fail
python manage.py migrate || goto fail
python verify_project.py || goto fail
python manage.py test || goto fail
python backup_database.py || goto fail
echo ALL CHECKS PASSED. Backup is in backups folder.
pause
exit /b 0
:fail
echo CHECK FAILED. Read the error above. No success claimed.
pause
exit /b 1
