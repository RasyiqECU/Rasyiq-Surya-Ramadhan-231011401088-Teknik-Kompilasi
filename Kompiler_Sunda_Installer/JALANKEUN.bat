@echo off
REM ============================================================
REM   JALANKEUN KOMPILER MINI BAHASA SUNDA (TANPA INSTALASI)
REM ============================================================
REM Klik dua kali file ieu pikeun mode interaktif.
REM Atawa, sered (drag) hiji file .sunda kana ikon file ieu
REM pikeun langsung ngajalankeun file éta.

cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo [GAGAL] Python teu kapendak di sistem ieu, atawa teu aya di PATH.
    echo.
    echo Mangga instal Python heula ti: https://www.python.org/downloads/
    echo Pastikeun pilihan "Add Python to PATH" dipariksa waktu nginstal.
    echo.
    pause
    exit /b 1
)

if "%~1"=="" (
    python jalankeun.py
) else (
    python jalankeun.py "%~1"
)

echo.
pause
