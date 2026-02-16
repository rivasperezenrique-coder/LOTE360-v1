#!/bin/bash
# setup.sh

set -e  # Detener ejecución si hay algún error

echo "=== Configuración del entorno virtual ==="

# Verificar si Python3 está instalado
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 no está instalado"
    exit 1
fi

# Crear entorno virtual
echo "Creando entorno virtual..."
python3 -m venv venv

# Activar entorno virtual
echo "Activando entorno virtual..."
source venv/bin/activate

# Actualizar pip
echo "Actualizando pip..."
pip install --upgrade pip

# Instalar dependencias
echo "Instalando dependencias..."
pip install pandas numpy matplotlib

# Listar paquetes instalados
echo ""
echo "Paquetes instalados:"
pip list

echo ""
echo "=== Configuración completada ==="
echo "Para activar el entorno virtual manualmente, ejecuta:"
echo "source venv/bin/activate"