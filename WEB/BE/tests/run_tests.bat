@echo off
cd /d "%~dp0\.."
set "PY=python"
if exist "venv\Scripts\python.exe" set "PY=venv\Scripts\python.exe"

echo [1/6] Chay test M1 (Auth, Refresh Rotation, Logout, RBAC)...
"%PY%" tests\test_auth_flow.py
if errorlevel 1 exit /b 1

echo [2/6] Chay test M3 (Tieu luan)...
"%PY%" tests\test_essay_flow.py
if errorlevel 1 exit /b 1

echo [3/6] Chay test M4 (Dang ky Do an)...
"%PY%" tests\test_project_flow.py
if errorlevel 1 exit /b 1

echo [4/6] Chay test M5 (Moc nop Do an)...
"%PY%" tests\test_milestone_flow.py
if errorlevel 1 exit /b 1

echo [5/6] Chay test M6 (Nhan xet, diem, cong bo, thong ke)...
"%PY%" tests\test_result_flow.py
if errorlevel 1 exit /b 1

echo [6/6] Chay test Full E2E (Auth + M4 -> M5 -> M6)...
"%PY%" tests\test_submission_e2e_flow.py
if errorlevel 1 exit /b 1
