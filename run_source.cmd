@echo off
rem Run OTIS_CULLING directly from source (for development). Uses the build environment.
setlocal
cd /d "%~dp0"
if not exist ".venv-build\Scripts\python.exe" (
    echo Chua co moi truong .venv-build. Chay build.cmd mot lan truoc.
    pause
    exit /b 1
)
set "PYTHONPATH=%~dp0src"
".venv-build\Scripts\python.exe" launch.py
