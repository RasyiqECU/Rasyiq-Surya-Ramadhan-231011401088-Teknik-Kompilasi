@echo off
REM ============================================================
REM   UNINSTALLER KOMPILER MINI BAHASA SUNDA (Windows)
REM ============================================================
REM Cara pamakéan: klik dua kali file ieu, atawa jalankeun
REM tina Command Prompt: uninstall.bat
REM ============================================================

echo ============================================================
echo   UNINSTALLER - Kompiler Mini Bahasa Sunda
echo ============================================================

REM Kaluar ti virtual environment lamun keur aktif
if defined VIRTUAL_ENV (
    echo [!] Keur aya di jero virtual environment.
    echo     Nyobian kaluar ti venv...
    call deactivate 2>nul
)

echo.
echo Ngahapus virtual environment (.venv)...
if exist .venv (
    rmdir /s /q .venv
    echo  -^> Folder .venv parantos hasil dihapus.
) else (
    echo  -^> Folder .venv teu kapendak, diliwatan.
)

echo.
echo Ngabersihkeun file cache jeung build (egg-info, pycache)...

REM Ngahapus metadata package
if exist sunda-compiler.egg-info rmdir /s /q sunda-compiler.egg-info
if exist sunda_compiler.egg-info rmdir /s /q sunda_compiler.egg-info
if exist basa-sunda-compiler.egg-info rmdir /s /q basa-sunda-compiler.egg-info
if exist basa_sunda_compiler.egg-info rmdir /s /q basa_sunda_compiler.egg-info
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Ngahapus sakabéh folder __pycache__ di jero direktori ieu
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"

echo.
echo ============================================================
echo   UNINSTALL RENGSE!
echo ============================================================
echo Paréntah kompiler katut sakabéh environment-na parantos dihapus.
echo Hatur nuhun!
echo.
pause