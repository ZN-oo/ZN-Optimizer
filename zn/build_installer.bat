@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo ================================================
echo        ZN OPTIMIZER - INSTALADOR WINDOWS
echo ================================================

echo [1/2] Gerando o executavel do aplicativo...
call build.bat
if errorlevel 1 exit /b 1

set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not defined ISCC for /f "delims=" %%I in ('where ISCC.exe 2^>nul') do if not defined ISCC set "ISCC=%%I"

if not defined ISCC (
    echo.
    echo O executavel foi criado, mas o compilador Inno Setup 6 nao foi encontrado.
    echo Instale o Inno Setup 6 e execute este arquivo novamente:
    echo https://jrsoftware.org/isdl.php
    echo.
    echo O executavel portatil continua disponivel em:
    echo dist\ZN Optimizer.exe
    pause
    exit /b 2
)

echo.
echo [2/2] Criando instalador Setup.exe...
"%ISCC%" "installer\ZN_Optimizer.iss"
if errorlevel 1 goto erro

echo.
echo Gerando SHA256SUMS.txt para atualizacoes seguras...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$f=Get-ChildItem 'dist\installer\ZN_Optimizer_Setup_*.exe' | Sort-Object LastWriteTime -Descending | Select-Object -First 1; if (-not $f) { exit 1 }; $h=(Get-FileHash -Algorithm SHA256 $f.FullName).Hash.ToLower(); [System.IO.File]::WriteAllText((Join-Path $f.DirectoryName 'SHA256SUMS.txt'), ($h + '  ' + $f.Name + [Environment]::NewLine), ([System.Text.UTF8Encoding]::new($false)))"
if errorlevel 1 goto erro

echo.
echo INSTALADOR CRIADO COM SUCESSO!
echo Arquivo: dist\installer\ZN_Optimizer_Setup_1.2.0.exe
pause
exit /b 0

:erro
echo.
echo ERRO: O Inno Setup nao conseguiu compilar o instalador.
pause
exit /b 1
