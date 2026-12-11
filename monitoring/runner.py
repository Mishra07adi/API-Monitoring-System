import logging
import time
from datetime import timedelta

from django.db import close_old_connections
from django.utils import timezone

logger = logging.getLogger(__name__)


def run_pass(log=logger.info):
    from apis.models import MonitoredAPI
    from monitoring.services import run_check
    now = timezone.now()
    for api in MonitoredAPI.objects.filter(is_active=True).select_related('owner'):
        if api.last_checked is None or now >= api.last_checked + timedelta(minutes=api.interval_min):
            r = run_check(api)
            log(f'{api.name}: {"UP" if r.is_success else "DOWN"} {r.response_time_ms}ms')


def run_loop(tick=15, once=False, log=logger.info):
    while True:
        try:
            run_pass(log)
        except Exception:  # keep the scheduler alive across transient DB/network errors
            logger.exception('monitor pass failed')
        finally:
            close_old_connections()
        if once:
            return
        time.sleep(tick)
