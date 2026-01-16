#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from pathlib import Path

def main():
    # ------------------------------------------------------------------
    # CLEAN ARCHITECTURE FIX
    # ------------------------------------------------------------------
    # 1. Obtenemos la ruta donde vive este manage.py (ej: .../proyecto/infrastructure)
    current_path = Path(__file__).resolve().parent
    
    # 2. Obtenemos la raíz del proyecto (ej: .../proyecto)
    root_path = current_path.parent
    
    # 3. Insertamos la raíz en el sys.path de Python.
    # Esto permite que los imports como 'from infrastructure.apps...' funcionen
    sys.path.append(str(root_path))
    # ------------------------------------------------------------------

    # Apuntamos a la configuración usando la ruta completa
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'infrastructure.config.settings')
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()