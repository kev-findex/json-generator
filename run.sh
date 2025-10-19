#!/bin/bash
# Script helper para ejecutar sin tener que activar manualmente el venv

# Verificar que existe el entorno virtual
if [ ! -d "venv" ]; then
    echo "Error: No se encontró el entorno virtual."
    echo "Ejecuta primero: bash setup.sh"
    exit 1
fi

# Ejecutar el script con el Python del venv
./venv/bin/python index.py "$@"
