@echo off
REM ============================================================
REM   INSTALLER KOMPILER MINI BAHASA SUNDA
REM   Pikeun sistem operasi Windows (Venv Edition)
REM ============================================================
REM Cara pamakéan: klik dua kali file ieu, atawa jalankeun
REM tina Command Prompt: install.bat

setlocal enabledelayedexpansion

REM Hapus garis miring-tukang (trailing backslash) ti %~dp0
set "FOLDER_IEU=%~dp0"
if "%FOLDER_IEU:~-1%"=="\" set "FOLDER_IEU=%FOLDER_IEU:~0,-1%"

echo ============================================================
echo   INSTALLER KOMPILER MINI BAHASA SUNDA v1.0.0
echo   (Dialek Wewengkon Kuningan - Cilimus)
echo ============================================================
echo.

REM ---------- 1. Pilari paréntah Python anu valid ----------
set PYTHON_CMD=

REM Nyobian Python Launcher (py) anu biasana kebal jebakan Windows Store
py --version >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_CMD=py
    goto :python_found
)

REM Nyobian python biasa, dites éksékusina
python -c "print(1)" >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_CMD=python
    goto :python_found
)

REM Nyobian python3
python3 -c "print(1)" >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_CMD=python3
    goto :python_found
)

echo [ERROR] Python teu kapendak atawa kahalangan ku Microsoft Store!
echo Mangga instal Python 3.8+ heula ti: https://www.python.org/downloads/
echo PENTING: Pastikeun pilihan "Add Python to PATH" dipariksa waktu nginstal.
echo Lamun geus diinstal, pareuman "App execution aliases" di Settings Windows.
echo.
pause
exit /b 1

:python_found
echo [1/3] Python kapendak ngagunakeun paréntah: %PYTHON_CMD%
%PYTHON_CMD% --version
echo.

REM ---------- 2. Ngadamel virtual environment ----------
echo [2/3] Ngadamel virtual environment dina folder .venv ...
%PYTHON_CMD% -m venv .venv

REM Cek naha .venv hasil dijieun
if not exist .venv\Scripts\activate.bat (
    echo [ERROR] Gagal ngadamel virtual environment! Pastikeun Python ka-instal bener.
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat

REM ---------- 3. Nginstal package ----------
echo [3/3] Nginstal Kompiler Mini Bahasa Sunda...
REM Mastikeun pip up-to-date sangkan leuwih aman
python -m pip install --upgrade pip --quiet
pip install -e "%FOLDER_IEU%" --quiet

if errorlevel 1 (
    echo.
    echo [GAGAL] Aya kasalahan waktu nginstal.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   INSTALASI RENGSE!
echo ============================================================
echo.
echo Cara pamakéan (saban muka terminal anyar, aktifkeun heula venv-na):
echo   .venv\Scripts\activate.bat
echo.
echo Tuluy jalankeun compiler ku command 'sunda' atawa 'sundac':
echo   sunda conto.sunda
echo   python -m sunda_compiler
echo.
echo ============================================================
echo   Ngajalankeun tes otomatis ayeuna (conto.sunda)...
echo ============================================================
REM Sesuaikan 'conto.sunda' atau 'conto.snd' dengan file tes yang Anda punya
sunda conto.sunda

pause