from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from monitoring.services import run_check

from .forms import APIForm
from .models import MonitoredAPI


def _own(request, pk):
    return get_object_or_404(MonitoredAPI, pk=pk, owner=request.user)


@login_required
def api_list(request):
    apis = request.user.apis.all()
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '')
    if q:
        apis = apis.filter(name__icontains=q) | apis.filter(url__icontains=q)
    if status in ('up', 'down', 'unknown'):
        apis = apis.filter(last_status=status)
    return render(request, 'apis/list.html', {'apis': apis, 'q': q, 'status': status})


@login_required
def api_add(request):
    form = APIForm(request.POST or None)
    if form.is_valid():
        api = form.save(commit=False)
        api.owner = request.user
        api.save()
        run_check(api)
        messages.success(request, f'"{api.name}" added and checked once.')
        return redirect(api)
    return render(request, 'apis/form.html', {'form': form, 'title': 'Add API'})


@login_required
def api_detail(request, pk):
    api = _own(request, pk)
    checks = list(api.checks.all()[:50])
    chart = [{'t': c.checked_at.strftime('%H:%M:%S'), 'ms': c.response_time_ms, 'ok': c.is_success}
             for c in reversed(checks)]
    return render(request, 'apis/detail.html', {
        'api': api, 'checks': checks[:15], 'chart': chart,
        'incidents': api.incidents.all()[:5],
    })


@login_required
def api_edit(request, pk):
    api = _own(request, pk)
    form = APIForm(request.POST or None, instance=api)
    if form.is_valid():
        form.save()
        messages.success(request, 'API updated.')
        return redirect(api)
    return render(request, 'apis/form.html', {'form': form, 'title': f'Edit {api.name}'})


@login_required
def api_delete(request, pk):
    api = _own(request, pk)
    if request.method == 'POST':
        api.delete()
        messages.success(request, 'API deleted.')
        return redirect('api_list')
    return render(request, 'apis/confirm_delete.html', {'api': api})


@login_required
@require_POST
def api_check(request, pk):
    api = _own(request, pk)
    r = run_check(api)
    messages.info(request, f'Check finished: {"UP" if r.is_success else "DOWN"} ({r.response_time_ms} ms).')
    return redirect(api)
