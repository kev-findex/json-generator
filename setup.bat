@echo off
REM Script de configuración inicial para Windows

echo Creando entorno virtual...
python -m venv venv

echo Activando entorno virtual...
call venv\Scripts\activate.bat

echo Instalando dependencias...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Configuracion completada!
echo.
echo Para usar el script:
echo   1. Activa el entorno: venv\Scripts\activate
echo   2. Ejecuta: python index.py [opciones]
echo   3. Desactiva cuando termines: deactivate
