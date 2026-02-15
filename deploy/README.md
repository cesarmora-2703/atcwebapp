# Despliegue cleanApp (Gunicorn + Nginx)

## Arranque de Gunicorn

Desde la **raíz del proyecto** (donde está `infrastructure/`):

```bash
uv run gunicorn infrastructure.config.wsgi:application -c infrastructure/gunicorn.conf.py
```

O sin `uv`:

```bash
gunicorn infrastructure.config.wsgi:application -c infrastructure/gunicorn.conf.py
```

La configuración está en `infrastructure/gunicorn.conf.py` (bind, workers, timeout, logs).

## Systemd

Ver `gunicorn.service` en este directorio. Copiar a `/etc/systemd/system/` y ajustar rutas y usuario.

## Nginx

Ver `nginx_cleanapp.conf` en este directorio. Incluir en los sites de Nginx y ajustar dominio y rutas SSL.
