"""Gunicorn config. With RUN_MONITOR_IN_WEB=1 the scheduler runs as a thread inside the
single web worker, so a free single-service host can both serve the UI and run checks."""
import os
import threading

workers = 1
threads = 4
bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"
timeout = 60


def post_worker_init(worker):
    if os.environ.get('RUN_MONITOR_IN_WEB') == '1':
        from monitoring.runner import run_loop
        threading.Thread(target=run_loop, kwargs={'tick': 15}, daemon=True, name='monitor').start()
