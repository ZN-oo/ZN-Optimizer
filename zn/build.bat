@echo off
setlocal
cd /d "%~dp0"
echo ========================================
echo        ZN OPTIMIZER - BUILD
 echo ========================================
py -m pip install --upgrade pip
py -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto erro
py -m PyInstaller --noconfirm --clean --noconsole --onefile --name "ZN Optimizer" --add-data "data;data" --add-data "assets;assets" --icon "assets\zn_optimizer.ico" main.py
if errorlevel 1 goto erro
echo.
echo Build concluido. O executavel esta em: dist\ZN Optimizer.exe
pause
exit /b 0
:erro
echo.
echo Ocorreu um erro durante a instalacao ou compilacao.
pause
exit /b 1
