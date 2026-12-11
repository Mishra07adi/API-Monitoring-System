import logging

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def _recipient(api):
    from core.models import AlertSettings
    return AlertSettings.for_user(api.owner)


def _send(subject, body, to):
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [to], fail_silently=False)
        return True
    except Exception:  # never let a mail failure break monitoring
        logger.exception('Alert email to %s failed', to)
        return False


def notify_down(api, incident):
    cfg = _recipient(api)
    if not (cfg.email and cfg.notify_down):
        return False
    body = (f'{api.name} is DOWN.\n\nURL: {api.method} {api.url}\n'
            f'Reason: {incident.reason}\nStarted: {incident.started_at:%Y-%m-%d %H:%M:%S} UTC\n')
    return _send(f'[ALERT] {api.name} is DOWN', body, cfg.email)


def notify_recovery(api, incident):
    cfg = _recipient(api)
    if not (cfg.email and cfg.notify_recovery):
        return False
    mins = int(incident.duration.total_seconds() // 60)
    body = (f'{api.name} has RECOVERED.\n\nURL: {api.method} {api.url}\n'
            f'Downtime: about {mins} min\nOriginal error: {incident.reason}\n')
    return _send(f'[RESOLVED] {api.name} is back UP', body, cfg.email)
