from django.conf import settings
from django.db import models


class AlertSettings(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='alert_settings')
    email = models.EmailField(blank=True, help_text='Where alerts are sent. Leave empty to disable email alerts.')
    notify_down = models.BooleanField(default=True, verbose_name='Email me when an API goes down')
    notify_recovery = models.BooleanField(default=True, verbose_name='Email me when an API recovers')

    @classmethod
    def for_user(cls, user):
        obj, _ = cls.objects.get_or_create(user=user, defaults={'email': user.email})
        return obj
