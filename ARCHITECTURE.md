# API Monitoring System — Architecture Plan

## Goal
Register HTTP APIs, probe them on a schedule, record uptime/latency, open incidents on failure, and present it all in a web UI.

## Stack
Python 3.12 · Django 5 · SQLite (swap to Postgres via settings) · `requests` for probes · Django templates + hand-written CSS · Chart.js (CDN) for charts.

## Layout
```
config/        project settings, root urls
core/          landing page, auth (login/register/logout), dashboard, settings
apis/          MonitoredAPI model + CRUD screens (list, add, detail, edit, delete)
monitoring/    CheckResult + Incident models, checker service, logs/incidents/reports
               screens, `run_monitor` management command (scheduler loop)
templates/     base.html (sidebar shell), landing + per-app templates
static/css/    app.css
```

## Data model
- **MonitoredAPI**: owner, name, url, method, headers(JSON), body, expected_status, timeout_s, interval_min, is_active, last_status (up/down/unknown), last_checked, last_response_ms
- **CheckResult**: api, status_code, response_time_ms, is_success, error, checked_at
- **Incident**: api, started_at, resolved_at, reason

## Core flow
`run_monitor` loop (or "Check now" button) → `monitoring.services.run_check(api)` → saves CheckResult → updates API's last_* fields → opens an Incident on first failure / resolves it on recovery.

## Screens & URLs
| Screen | URL | Auth |
|---|---|---|
| Landing / home | `/` | public |
| Login / Register | `/accounts/login/`, `/accounts/register/` | public |
| Dashboard | `/dashboard/` | yes |
| All APIs | `/apis/` | yes |
| Add API | `/apis/add/` | yes |
| API detail (chart, recent checks, Check now) | `/apis/<id>/` | yes |
| Edit / Delete API | `/apis/<id>/edit/`, `/apis/<id>/delete/` | yes |
| Check logs (filterable) | `/logs/` | yes |
| Incidents | `/incidents/` | yes |
| Reports (uptime 24h/7d/30d) | `/reports/` | yes |
| Settings (account, password) | `/settings/` | yes |

Sidebar: Dashboard · APIs · Add API · Logs · Incidents · Reports · Settings.

## Security / scope notes
- Every query is scoped to `request.user`; only http/https URLs accepted.
- Probes are made server-side, so deploy with network egress rules if exposing to untrusted users (SSRF).
- Out of scope for v1: Slack alerts, Celery, REST API.

## Email alerts
`core.AlertSettings` (per user: email, notify_down, notify_recovery) is edited on the Settings screen. `monitoring.alerts` sends one email when an incident opens and one when it resolves (repeat failures do not re-send). Mail failures are logged and never break a check. Backend is console by default; set `EMAIL_BACKEND`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` (and optionally `EMAIL_HOST`, `EMAIL_PORT`, `DEFAULT_FROM_EMAIL`) for SMTP.

## Dashboard data flow
`/dashboard/data/` returns JSON (stats, per-API status, incidents, last-30-minute series). The dashboard renders from it and re-polls every 15s. `manage.py seed_demo --user <name>` adds real public endpoints (GitHub, JSONPlaceholder, Open-Meteo, Cat Facts, HTTPBin incl. one deliberate 500).
