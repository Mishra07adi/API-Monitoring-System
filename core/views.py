from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Avg
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from monitoring.models import Incident
from monitoring.services import run_check

from .forms import AlertSettingsForm
from .models import AlertSettings


def landing(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'core/landing.html')


def register(request):
    if not settings.ALLOW_REGISTRATION:
        return render(request, 'registration/register_closed.html', status=403)
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect('dashboard')
    return render(request, 'registration/register.html', {'form': form})


def _dashboard_data(user):
    apis = user.apis.all()
    day = timezone.now() - timedelta(days=1)
    avg = user.apis.filter(checks__checked_at__gte=day).aggregate(a=Avg('checks__response_time_ms'))['a']
    incidents = Incident.objects.filter(api__owner=user).select_related('api')
    series = []
    for a in apis:
        pts = list(a.checks.filter(checked_at__gte=timezone.now() - timedelta(minutes=30)).values('checked_at', 'response_time_ms', 'is_success')[:30])[::-1]
        series.append({'id': a.pk, 'name': a.name,
                       'points': [{'t': p['checked_at'].isoformat(), 'ms': p['response_time_ms'],
                                   'ok': p['is_success']} for p in pts]})
    return {
        'stats': {'total': apis.count(), 'up': apis.filter(last_status='up').count(),
                  'down': apis.filter(last_status='down').count(),
                  'avg_ms': round(avg) if avg else None,
                  'open_incidents': incidents.filter(resolved_at__isnull=True).count()},
        'apis': [{'id': a.pk, 'name': a.name, 'status': a.last_status, 'ms': a.last_response_ms,
                  'checked': a.last_checked.isoformat() if a.last_checked else None} for a in apis],
        'incidents': [{'api': i.api.name, 'id': i.api_id, 'open': i.is_open, 'reason': i.reason,
                       'started': i.started_at.isoformat()} for i in incidents[:5]],
        'series': series,
    }


@login_required
def dashboard(request):
    return render(request, 'core/dashboard.html', {'initial': _dashboard_data(request.user)})


@login_required
def dashboard_data(request):
    return JsonResponse(_dashboard_data(request.user))


@login_required
@require_POST
def check_all(request):
    n = 0
    for api in request.user.apis.filter(is_active=True):
        run_check(api)
        n += 1
    messages.info(request, f'Ran {n} check(s).')
    return redirect('dashboard')


@login_required
def settings_page(request):
    cfg = AlertSettings.for_user(request.user)
    form = AlertSettingsForm(request.POST or None, instance=cfg)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Alert settings saved.')
        return redirect('settings')
    return render(request, 'core/settings.html', {
        'form': form, 'console': 'console' in settings.EMAIL_BACKEND})


@login_required
@require_POST
def test_email(request):
    cfg = AlertSettings.for_user(request.user)
    if not cfg.email:
        messages.error(request, 'Save an alert email first.')
    else:
        try:
            send_mail('API Monitor test email', 'Alerts are working.', settings.DEFAULT_FROM_EMAIL,
                      [cfg.email], fail_silently=False)
            messages.success(request, f'Test email sent to {cfg.email}.')
        except Exception as exc:
            messages.error(request, f'Sending failed: {exc}')
    return redirect('settings')
