from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg
from django.shortcuts import render
from django.utils import timezone

from .models import CheckResult, Incident
from .services import uptime_pct


@login_required
def logs(request):
    qs = CheckResult.objects.filter(api__owner=request.user).select_related('api')
    api_id, result = request.GET.get('api', ''), request.GET.get('result', '')
    if api_id.isdigit():
        qs = qs.filter(api_id=api_id)
    if result == 'ok':
        qs = qs.filter(is_success=True)
    elif result == 'fail':
        qs = qs.filter(is_success=False)
    page = Paginator(qs, 25).get_page(request.GET.get('page'))
    return render(request, 'monitoring/logs.html', {
        'page': page, 'apis': request.user.apis.all(), 'api_id': api_id, 'result': result})


@login_required
def incidents(request):
    qs = Incident.objects.filter(api__owner=request.user).select_related('api')
    return render(request, 'monitoring/incidents.html', {
        'incidents': qs[:100], 'open_count': qs.filter(resolved_at__isnull=True).count()})


@login_required
def reports(request):
    now = timezone.now()
    rows = []
    for api in request.user.apis.all():
        rows.append({
            'api': api,
            'u24': uptime_pct(api, now - timedelta(days=1)),
            'u7': uptime_pct(api, now - timedelta(days=7)),
            'u30': uptime_pct(api, now - timedelta(days=30)),
            'avg': api.checks.filter(checked_at__gte=now - timedelta(days=7))
                      .aggregate(a=Avg('response_time_ms'))['a'],
            'checks': api.checks.filter(checked_at__gte=now - timedelta(days=7)).count(),
        })
    return render(request, 'monitoring/reports.html', {'rows': rows})
