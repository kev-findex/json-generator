#!/bin/bash
# Instalación sin sudo usando pip con --user

echo "Instalando dependencias en el directorio de usuario..."
pip3 install --user boto3

echo ""
echo "✓ Instalación completada!"
echo ""
echo "Ahora puedes ejecutar directamente:"
echo "  python3 index.py [opciones]"
