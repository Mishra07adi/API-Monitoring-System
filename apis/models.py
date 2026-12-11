from django.conf import settings
from django.db import models
from django.urls import reverse


class MonitoredAPI(models.Model):
    METHODS = [(m, m) for m in ('GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD')]
    UNKNOWN, UP, DOWN = 'unknown', 'up', 'down'
    STATUSES = [(UNKNOWN, 'Unknown'), (UP, 'Up'), (DOWN, 'Down')]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='apis')
    name = models.CharField(max_length=100)
    url = models.URLField(max_length=500)
    method = models.CharField(max_length=6, choices=METHODS, default='GET')
    headers = models.TextField(blank=True, help_text='JSON object, e.g. {"Authorization": "Bearer ..."}')
    body = models.TextField(blank=True)
    expected_status = models.PositiveSmallIntegerField(default=200)
    timeout_s = models.PositiveSmallIntegerField(default=10, verbose_name='Timeout (seconds)')
    interval_min = models.PositiveSmallIntegerField(default=5, verbose_name='Check every (minutes)')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    last_status = models.CharField(max_length=7, choices=STATUSES, default=UNKNOWN)
    last_checked = models.DateTimeField(null=True, blank=True)
    last_response_ms = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('api_detail', args=[self.pk])
