from django import forms

from .models import AlertSettings


class AlertSettingsForm(forms.ModelForm):
    class Meta:
        model = AlertSettings
        fields = ['email', 'notify_down', 'notify_recovery']
