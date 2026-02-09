#!/bin/bash
# copiar este archivo en el servidor con el comando scp deploy_0.sh cmc@ip_servidor:/home/cmc

echo "🚀 Iniciando despliegue inicial de cleanApp..."

# 1. Ir al directorio del home
cd /home/cmc || exit

# 2. Descargar los últimos cambios de main
# Clonando el repositorio
echo "📥 Bajando código..."
git clone git@github.com:cesarmora-2703/cleanApp.git

# 3. Sincronizar dependencias (Python)
# Entrar a la carpeta del proyecto
cd /home/cmc/cleanApp || exit
echo "📦 Instalando librerías con uv..."
source .venv/bin/activate
uv sync

# 4. Aplicar migraciones a la Base de Datos
echo "🗄️ Migrando base de datos..."
uv run python infrastructure/manage.py migrate

# 5. Instalar dependencias de Node y compilar Tailwind
echo "🎨 Compilando Tailwind CSS..."
uv run python infrastructure/manage.py tailwind install --no-input
uv run python infrastructure/manage.py tailwind build

# 6. Recolectar estáticos
echo "static Recolectando archivos estáticos..."
uv run python infrastructure/manage.py collectstatic --no-input

# 7. Reiniciar Gunicorn para que tome el nuevo código
echo "🔄 Reiniciando servidor..."
sudo systemctl restart gunicorn

echo "✅ ¡Despliegue completado con éxito!"