import json

from django import forms

from monitoring.netguard import blocked_reason

from .models import MonitoredAPI


class APIForm(forms.ModelForm):
    class Meta:
        model = MonitoredAPI
        fields = ['name', 'url', 'method', 'headers', 'body', 'expected_status',
                  'timeout_s', 'interval_min', 'is_active']
        widgets = {'headers': forms.Textarea(attrs={'rows': 3}), 'body': forms.Textarea(attrs={'rows': 3})}

    def clean_url(self):
        url = self.cleaned_data['url']
        if not url.lower().startswith(('http://', 'https://')):
            raise forms.ValidationError('Only http and https URLs are allowed.')
        reason = blocked_reason(url)
        if reason:
            raise forms.ValidationError(reason)
        return url

    def clean_headers(self):
        raw = self.cleaned_data['headers'].strip()
        if raw:
            try:
                if not isinstance(json.loads(raw), dict):
                    raise ValueError
            except ValueError:
                raise forms.ValidationError('Headers must be a valid JSON object.')
        return raw

    def clean_interval_min(self):
        v = self.cleaned_data['interval_min']
        if v < 1:
            raise forms.ValidationError('Minimum interval is 1 minute.')
        return v

    def clean_timeout_s(self):
        v = self.cleaned_data['timeout_s']
        if not 1 <= v <= 60:
            raise forms.ValidationError('Timeout must be between 1 and 60 seconds.')
        return v
