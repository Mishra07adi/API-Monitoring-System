# API Monitoring System
See `ARCHITECTURE.md` for the design.

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver          # web UI -> http://127.0.0.1:8000
.venv/bin/python manage.py run_monitor        # scheduler (separate terminal)
.venv/bin/python manage.py test
```

Real demo data: `.venv/bin/python manage.py seed_demo --user <your-username>`

Real email alerts (Gmail example; use an app password):
```bash
export EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend EMAIL_HOST_USER=you@gmail.com EMAIL_HOST_PASSWORD=app-password
```
Set these in the shell that starts **both** `runserver` and `run_monitor`, then set your alert address in Settings.
