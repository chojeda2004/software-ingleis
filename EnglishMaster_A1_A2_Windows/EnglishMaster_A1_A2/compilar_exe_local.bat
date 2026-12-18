@echo off
chcp 65001 >nul
title Compilador - English Master Academy (Ventana nativa)
echo ============================================================
echo   ENGLISH MASTER ACADEMY - COMPILAR EXE NATIVO
echo ============================================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] No se encontro Python. Instala Python 3.11 o superior.
    pause
    exit /b 1
)

echo [1/4] Instalando dependencias de escritorio...
python -m pip install --upgrade pip pyinstaller -r requirements.txt
if errorlevel 1 (
    echo [ERROR] No se pudieron instalar las dependencias.
    pause
    exit /b 1
)

if not exist "assets\MicrosoftEdgeWebview2Setup.exe" (
    echo.
    echo [2/4] Descargando Microsoft WebView2 Evergreen Bootstrapper...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://go.microsoft.com/fwlink/p/?LinkId=2124703' -OutFile 'assets\MicrosoftEdgeWebview2Setup.exe'"
    if errorlevel 1 (
        echo [ERROR] No se pudo descargar el instalador de WebView2.
        pause
        exit /b 1
    )
)

if not exist "assets\MicrosoftEdgeWebview2Setup.exe" (
    echo [ERROR] Falta MicrosoftEdgeWebview2Setup.exe.
    pause
    exit /b 1
)

echo.
echo [3/4] Compilando aplicacion de escritorio nativa...
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name "EnglishMaster_A1_A2" ^
    --icon "assets\icon.ico" ^
    --add-data "app;app" ^
    --add-data "assets\MicrosoftEdgeWebview2Setup.exe;assets" ^
    --collect-all webview ^
    --collect-all pythonnet ^
    --collect-all clr_loader ^
    --hidden-import clr ^
    --hidden-import webview.platforms.edgechromium ^
    main.py

if errorlevel 1 (
    echo [ERROR] Ocurrio un problema durante la compilacion.
    pause
    exit /b 1
)

echo.
echo [4/4] EXE creado correctamente:
echo    %cd%\dist\EnglishMaster_A1_A2.exe
echo.
explorer "%cd%\dist"
pause
