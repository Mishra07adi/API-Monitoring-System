import json
import time

import requests
from django.utils import timezone

from urllib.parse import urljoin

from . import alerts
from .netguard import blocked_reason
from .models import CheckResult, Incident


class BlockedTarget(Exception):
    pass


def run_check(api):
    """Probe one API, store the result, and open/resolve incidents."""
    headers = json.loads(api.headers) if api.headers.strip() else {}
    status_code, error, ok = None, '', False
    start = time.perf_counter()
    try:
        url, resp = api.url, None
        for _ in range(6):  # follow redirects manually so every hop is checked
            reason = blocked_reason(url)
            if reason:
                raise BlockedTarget(reason)
            resp = requests.request(api.method, url, headers=headers,
                                    data=api.body.encode() or None, timeout=api.timeout_s,
                                    allow_redirects=False)
            if resp.is_redirect and resp.headers.get('Location'):
                url = urljoin(url, resp.headers['Location'])
                continue
            break
        status_code = resp.status_code
        ok = status_code == api.expected_status
        if not ok:
            error = f'Expected {api.expected_status}, got {status_code}'
    except BlockedTarget as exc:
        error = str(exc)
    except requests.RequestException as exc:
        error = f'{type(exc).__name__}: {exc}'[:300]
    ms = int((time.perf_counter() - start) * 1000)

    result = CheckResult.objects.create(api=api, status_code=status_code, response_time_ms=ms,
                                        is_success=ok, error=error)
    api.last_status = api.UP if ok else api.DOWN
    api.last_checked = result.checked_at
    api.last_response_ms = ms
    api.save(update_fields=['last_status', 'last_checked', 'last_response_ms'])

    open_incident = api.incidents.filter(resolved_at__isnull=True).first()
    if not ok and not open_incident:
        alerts.notify_down(api, Incident.objects.create(api=api, reason=error))
    elif ok and open_incident:
        open_incident.resolved_at = timezone.now()
        open_incident.save(update_fields=['resolved_at'])
        alerts.notify_recovery(api, open_incident)
    return result


def uptime_pct(api, since):
    qs = api.checks.filter(checked_at__gte=since)
    total = qs.count()
    return None if not total else round(qs.filter(is_success=True).count() * 100 / total, 2)
