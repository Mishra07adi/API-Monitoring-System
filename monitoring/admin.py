from django.contrib import admin

from .models import CheckResult, Incident

admin.site.register(CheckResult)
admin.site.register(Incident)
