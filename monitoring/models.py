from django.db import models


class CheckResult(models.Model):
    api = models.ForeignKey('apis.MonitoredAPI', on_delete=models.CASCADE, related_name='checks')
    status_code = models.PositiveSmallIntegerField(null=True, blank=True)
    response_time_ms = models.PositiveIntegerField(null=True, blank=True)
    is_success = models.BooleanField()
    error = models.CharField(max_length=300, blank=True)
    checked_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-checked_at']


class Incident(models.Model):
    api = models.ForeignKey('apis.MonitoredAPI', on_delete=models.CASCADE, related_name='incidents')
    started_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    reason = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ['-started_at']

    @property
    def is_open(self):
        return self.resolved_at is None

    @property
    def duration(self):
        from django.utils import timezone
        return (self.resolved_at or timezone.now()) - self.started_at
