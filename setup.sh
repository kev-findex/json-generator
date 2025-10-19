#!/bin/bash
# Script de configuración inicial

echo "Creando entorno virtual..."
python3 -m venv venv

echo "Activando entorno virtual..."
source venv/bin/activate

echo "Instalando dependencias..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "✓ Configuración completada!"
echo ""
echo "Para usar el script:"
echo "  1. Activa el entorno: source venv/bin/activate"
echo "  2. Ejecuta: python index.py [opciones]"
echo "  3. Desactiva cuando termines: deactivate"
