@echo off
cd /d "%~dp0\.."
set "PY=python"
if exist "venv\Scripts\python.exe" set "PY=venv\Scripts\python.exe"

echo [1/4] Chay test M3 (Tieu luan)...
"%PY%" tests\test_essay_flow.py
if errorlevel 1 exit /b 1

echo [2/4] Chay test M6 (Nhan xet, diem, cong bo, thong ke)...
"%PY%" tests\test_result_flow.py
if errorlevel 1 exit /b 1

echo [3/4] Chay test M5 (Moc nop Do an)...
"%PY%" tests\test_milestone_flow.py
if errorlevel 1 exit /b 1

echo [4/4] Chay test M4 (Dang ky Do an)...
"%PY%" tests\test_project_flow.py
if errorlevel 1 exit /b 1
