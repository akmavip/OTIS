@echo off
rem Build OTIS_CULLING.exe from this source tree with one command.
rem Requires: Windows x64, Python 3.12.10 (python.org installer, "py" launcher), Git.
setlocal
cd /d "%~dp0"

set "PY=py -3.12"
%PY% -c "import platform,sys; sys.exit(platform.python_version()!='3.12.10')" >nul 2>&1
if errorlevel 1 (
    echo Can Python 3.12.10 ^(64-bit^) cai bang trinh cai dat cua python.org.
    pause
    exit /b 1
)
where git >nul 2>&1
if errorlevel 1 (
    echo Can Git for Windows ^(co Git LFS^) trong PATH.
    pause
    exit /b 1
)

if not exist ".venv-build\Scripts\python.exe" (
    echo [1/3] Tao moi truong build .venv-build ...
    %PY% -m venv .venv-build || goto failed
)
echo [2/3] Cai dung phien ban thu vien theo requirements-windows-build.txt ...
".venv-build\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements-windows-build.txt || goto failed

echo [3/3] Dong goi OTIS_CULLING.exe ...
if exist "dist\release" rmdir /s /q "dist\release"
".venv-build\Scripts\python.exe" tools\package_windows.py --dist-dir dist\release || goto failed
copy /y "dist\release\OTIS_CULLING.exe" "OTIS_CULLING.exe" >nul || goto failed
echo.
echo Xong: %CD%\OTIS_CULLING.exe
echo Bao cao build: %CD%\dist\release\build-report.json
pause
exit /b 0

:failed
echo.
echo Build that bai. Xem thong bao loi o tren.
pause
exit /b 1
