from django.core.management.base import BaseCommand

from monitoring.runner import run_loop


class Command(BaseCommand):
    help = 'Continuously check all active APIs that are due.'

    def add_arguments(self, parser):
        parser.add_argument('--once', action='store_true', help='Run a single pass and exit')
        parser.add_argument('--tick', type=int, default=15, help='Seconds between passes')

    def handle(self, *args, **opts):
        self.stdout.write('Monitor started. Ctrl+C to stop.')
        run_loop(tick=opts['tick'], once=opts['once'], log=self.stdout.write)
