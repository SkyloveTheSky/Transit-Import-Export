@echo off
setlocal
cd /d "%~dp0\.."

python -m pip install --upgrade pyinstaller PyQt5 reportlab
if errorlevel 1 goto fail

python -m PyInstaller --noconfirm --clean packaging\IE.spec
if errorlevel 1 goto fail

if not exist release\IE mkdir release\IE
copy /Y dist\IE.exe release\IE\IE.exe
if exist data\logos xcopy /E /I /Y data\logos release\IE\data\logos
copy /Y packaging\LISEZMOI.txt release\IE\LISEZMOI.txt

echo.
echo IE.exe est pret : release\IE\IE.exe
exit /b 0

:fail
echo Construction interrompue.
exit /b 1
