"""
Gunicorn configuration for cleanApp deployment.
Run from project root:
  uv run gunicorn infrastructure.config.wsgi:application -c infrastructure/gunicorn.conf.py
  # or:
  gunicorn infrastructure.config.wsgi:application -c infrastructure/gunicorn.conf.py
"""
import os
import multiprocessing

# Project root (parent of infrastructure/)
_current_dir = os.path.dirname(os.path.abspath(__file__))
chdir = os.path.abspath(os.path.join(_current_dir, ".."))
pythonpath = chdir

bind = "127.0.0.1:8000"
workers = (2 * multiprocessing.cpu_count()) + 1
worker_class = "sync"
worker_tmp_dir = "/dev/shm"
timeout = 60
keepalive = 5

# Logging
accesslog = "-"
errorlog = "-"
capture_output = True
loglevel = "info"
