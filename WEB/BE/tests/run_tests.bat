@echo off
cd /d "%~dp0\.."
set "PY=python"
if exist "venv\Scripts\python.exe" set "PY=venv\Scripts\python.exe"

"%PY%" tests\run_docker_tests.py
exit /b %errorlevel%
