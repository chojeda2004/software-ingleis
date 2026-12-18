@echo off
chcp 65001 >nul
setlocal
title English Master Academy - Iniciar

echo ============================================================
echo   ENGLISH MASTER ACADEMY (A1 - A2)
echo   Aplicacion de escritorio nativa
echo ============================================================
echo.

if exist "%~dp0dist\EnglishMaster_A1_A2.exe" (
    start "" "%~dp0dist\EnglishMaster_A1_A2.exe"
    exit /b 0
)

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] No se encontro Python ni el ejecutable compilado.
    echo.
    echo Descarga y ejecuta EnglishMaster_A1_A2_Setup.exe
    echo desde GitHub Actions. Esta aplicacion no se abrira en un navegador.
    pause
    exit /b 1
)

python -c "import webview" >nul 2>nul
if errorlevel 1 (
    echo [INFO] Instalando el componente de ventana de escritorio...
    python -m pip install --upgrade -r "%~dp0requirements.txt"
    if errorlevel 1 (
        echo.
        echo [ERROR] No se pudo instalar PyWebView.
        echo Comprueba tu conexion e intenta nuevamente.
        pause
        exit /b 1
    )
)

if not exist "%~dp0assets\MicrosoftEdgeWebview2Setup.exe" (
    echo [INFO] Descargando el componente WebView2 de Microsoft...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://go.microsoft.com/fwlink/p/?LinkId=2124703' -OutFile '%~dp0assets\MicrosoftEdgeWebview2Setup.exe'"
)

if not exist "%~dp0assets\MicrosoftEdgeWebview2Setup.exe" (
    echo [AVISO] No se pudo descargar el instalador de WebView2.
    echo English Master intentara iniciar y mostrara instrucciones si falta.
)

start "" pythonw "%~dp0main.py"
if errorlevel 1 (
    echo [ERROR] No se pudo iniciar English Master.
    pause
)
exit /b 0
