<div align="center">

# 📡 API Monitoring System

**Know when your APIs break — before your users do.**

Register any HTTP endpoint, check it on a schedule, track response times, and get an incident and an email the moment it fails.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-4-FF6384?logo=chartdotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-ready-4169E1?logo=postgresql&logoColor=white)
![Deploy](https://img.shields.io/badge/Deploy-Render-46E3B7?logo=render&logoColor=black)

[Features](#-features) · [Quick start](#-quick-start) · [Architecture](#-architecture) · [Configuration](#-configuration) · [Deployment](#-deployment) · [Security](#-security)

</div>

---

## ✨ Features

| | |
|---|---|
| **Scheduled checks** | Per-API interval, HTTP method, headers (JSON), body, timeout and expected status code. |
| **Live dashboard** | Up/down counts, 24-hour average response time, a multi-series response-time chart and recent incidents. Refreshes every 15 seconds. |
| **Incident tracking** | An incident opens on the first failed check and resolves on the next success, with its duration recorded. |
| **Email alerts** | One email when an API goes down and one when it recovers. Repeated failures do not re-send. |
| **Logs and reports** | Filterable check history, plus uptime for 24 hours, 7 days and 30 days and average latency per API. |
| **Light / dark theme** | Follows your system until you choose; the choice is remembered. Charts re-colour live. |
| **Accessible, responsive UI** | WCAG AA contrast, keyboard focus states, skip link, mobile slide-in navigation. |
| **Multi-user** | Registration and login; every user only ever sees their own APIs. |
| **Deployment ready** | WhiteNoise static files, gunicorn, Postgres via `DATABASE_URL`, Render blueprint, SSRF protection. |

## 🖥 Screens

| Screen | URL | Purpose |
|---|---|---|
| Landing | `/` | Public home page with login and sign-up |
| Dashboard | `/dashboard/` | Live overview, chart, status table, incidents |
| My APIs | `/apis/` | Searchable and filterable list of endpoints |
| Add / Edit API | `/apis/add/`, `/apis/<id>/edit/` | Configure an endpoint and how it is checked |
| API detail | `/apis/<id>/` | Response-time chart, recent checks, **Check now** |
| Check Logs | `/logs/` | Every probe result, filter by API and outcome |
| Incidents | `/incidents/` | Open and resolved outages with duration |
| Reports | `/reports/` | Uptime (24h / 7d / 30d) and average latency |
| Settings | `/settings/` | Alert email, test email, password change |

## 🚀 Quick start

Requires **Python 3.12**.

```bash
git clone https://github.com/Mishra07adi/API-Monitoring-System.git
cd API-Monitoring-System

python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py runserver          # → http://127.0.0.1:8000
```

In a **second terminal**, start the scheduler (without it, APIs are only checked when added or when you press *Check now*):

```bash
source .venv/bin/activate
python manage.py run_monitor
```

Register an account on the landing page, then load real example data:

```bash
python manage.py seed_demo --user <your-username>
```

This adds six real public endpoints (GitHub, JSONPlaceholder, Open-Meteo, Cat Facts, HTTPBin, and one that deliberately returns HTTP 500) so the dashboard, incidents and alerts have live data to show. Seeded APIs use a 1-minute interval; raise it on each API's Edit page if you leave the monitor running.

### Run the tests

```bash
python manage.py test
```

Covers the incident lifecycle, alert emails, every screen, per-user data isolation, input validation, and the SSRF guard.

## 🏗 Architecture

```mermaid
flowchart LR
    U([User]) --> W[Django web app<br/>views + templates]
    W --> DB[(SQLite / Postgres)]
    S[run_monitor scheduler] -->|due APIs| C[services.run_check]
    W -->|Check now| C
    C -->|SSRF guard| T([Target API])
    C -->|CheckResult| DB
    C -->|open / resolve| I[Incident]
    I -->|first failure, recovery| E[Email alert]
```

```
config/        settings and root URLs
core/          landing, auth, dashboard (+ JSON feed), settings, AlertSettings model
apis/          MonitoredAPI model and CRUD screens
monitoring/    CheckResult + Incident models, check service, SSRF guard (netguard),
               scheduler (runner), email alerts, logs / incidents / reports, management commands
templates/     base shell and per-screen templates
static/css/    app.css — the full design system (tokens, components, light + dark)
```

**Data model**

- `MonitoredAPI`: owner, name, URL, method, headers, body, expected status, timeout, interval, active flag, plus last status, last check time and last response time
- `CheckResult`: API, status code, response time, success flag, error, timestamp
- `Incident`: API, start and resolve times, reason
- `AlertSettings`: user, alert email, notify-on-down, notify-on-recovery

**Check flow:** the scheduler (or **Check now**) calls `run_check`, which probes the URL with redirects followed manually so each hop is validated, stores a `CheckResult`, updates the API's status, and opens or resolves an `Incident`. Email alerts fire only on those state changes.

See [`ARCHITECTURE.md`](ARCHITECTURE.md) for the original design plan.

## ⚙️ Configuration

Everything is controlled by environment variables. With none set, the app runs in **development mode** (`DEBUG` on, SQLite, console email).

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_ENV` | *(unset = dev)* | Set to `production` for production behaviour |
| `SECRET_KEY` | — | **Required** in production |
| `ALLOWED_HOSTS` | — | Comma-separated hostnames |
| `CSRF_TRUSTED_ORIGINS` | — | Comma-separated origins, e.g. `https://example.com` |
| `DATABASE_URL` | SQLite file | Postgres connection string in production |
| `ALLOW_PRIVATE_TARGETS` | `1` dev / `0` prod | Allow probing loopback / private addresses |
| `ALLOW_REGISTRATION` | `1` | Set `0` to close public sign-ups |
| `RUN_MONITOR_IN_WEB` | — | `1` runs the scheduler inside the gunicorn process |
| `SECURE_SSL_REDIRECT` | `1` in prod | HTTPS redirect (disable only for local prod testing) |
| `EMAIL_BACKEND` | console | Use `django.core.mail.backends.smtp.EmailBackend` for real mail |
| `EMAIL_HOST` / `EMAIL_PORT` | `smtp.gmail.com` / `587` | SMTP server (TLS is on) |
| `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` | — | SMTP credentials (for Gmail, use an app password) |
| `DEFAULT_FROM_EMAIL` | `EMAIL_HOST_USER` | Sender address |

### Email alerts

By default emails are printed to the server console so you can see them without any setup. For real delivery:

```bash
export EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
export EMAIL_HOST_USER=you@gmail.com
export EMAIL_HOST_PASSWORD=<app-password>
```

Set these in the shell that starts **both** `runserver` and `run_monitor`, then add your address under **Settings** and use **Send test email** to confirm.

## ☁️ Deployment

The repo includes a [Render](https://render.com) blueprint (`render.yaml`) that creates a web service and a Postgres database, and runs the scheduler inside the web process.

1. Sign in to Render with GitHub.
2. **New → Blueprint**, select this repository, then **Apply**.
3. Render builds with `build.sh` (install, collect static files, migrate) and starts `gunicorn`.

Other hosts work too: use the included `Procfile`, set `DJANGO_ENV=production`, `SECRET_KEY`, `ALLOWED_HOSTS` and `DATABASE_URL`, and run `./build.sh` at build time.

> **Free-tier note:** free web services sleep when idle, and checks run inside that service, so monitoring pauses while it sleeps. Use an always-on instance, or run `python manage.py run_monitor` as a separate worker, for continuous monitoring.

## 🔒 Security

- **SSRF protection:** in production, probes to loopback, private, link-local and cloud-metadata addresses are refused at save time and again at request time, and every redirect hop is re-checked. Residual risk: DNS can change between the check and the request (DNS rebinding), so also restrict outbound network access at the host level for untrusted users.
- **Data isolation:** every query is scoped to the signed-in user; other users' API pages return 404.
- **Input validation:** only `http`/`https` URLs, and headers must be a valid JSON object.
- **Production hardening:** secure cookies, HTTPS redirect, proxy SSL header, `nosniff`, clickjacking protection, and a required `SECRET_KEY`.
- **Header values** (for example an `Authorization` token) are stored in the database in plain text. Use a read-only token, and avoid sharing the database.

## 🛣 Roadmap

- Slack / webhook alert channels
- Per-API pause and maintenance windows
- Public status page per user
- REST API and API tokens
- Background worker (Celery) for large numbers of APIs

## 🧰 Tech stack

Python 3.12 · Django 5.2 · `requests` · SQLite / PostgreSQL (`dj-database-url`, `psycopg`) · gunicorn · WhiteNoise · Chart.js · hand-written CSS design system (Fraunces + Manrope)
