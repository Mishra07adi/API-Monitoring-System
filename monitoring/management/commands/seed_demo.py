from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError

from apis.models import MonitoredAPI
from monitoring.services import run_check

# Real, public, no-auth endpoints. The last one deliberately returns 500 so the
# incident and email-alert flow can be seen on live data.
DEMO = [
    ('GitHub API', 'https://api.github.com', 200),
    ('JSONPlaceholder – Posts', 'https://jsonplaceholder.typicode.com/posts/1', 200),
    ('Open-Meteo – Delhi weather', 'https://api.open-meteo.com/v1/forecast?latitude=28.61&longitude=77.21&current_weather=true', 200),
    ('Cat Facts', 'https://catfact.ninja/fact', 200),
    ('HTTPBin – GET', 'https://httpbin.org/get', 200),
    ('HTTPBin – always 500 (demo failure)', 'https://httpbin.org/status/500', 200),
]


class Command(BaseCommand):
    help = 'Add real public API endpoints for a user and run a few checks to populate the dashboard.'

    def add_arguments(self, parser):
        parser.add_argument('--user', required=True)
        parser.add_argument('--rounds', type=int, default=3, help='Initial checks per API')
        parser.add_argument('--interval', type=int, default=1, help='Check interval in minutes')

    def handle(self, *a, **o):
        try:
            user = User.objects.get(username=o['user'])
        except User.DoesNotExist:
            raise CommandError(f'No such user: {o["user"]}')
        for name, url, status in DEMO:
            api, created = MonitoredAPI.objects.get_or_create(
                owner=user, url=url,
                defaults={'name': name, 'expected_status': status, 'interval_min': o['interval']})
            for _ in range(o['rounds']):
                r = run_check(api)
            self.stdout.write(f'{"added" if created else "exists"}: {name} -> {"UP" if r.is_success else "DOWN"} {r.response_time_ms}ms')
