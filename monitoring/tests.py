import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from django.contrib.auth.models import User
from django.test import TestCase

from apis.models import MonitoredAPI
from monitoring.models import Incident
from monitoring.services import run_check


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path == '/ok' else 500)
        self.end_headers()

    def log_message(self, *a):
        pass


class FlowTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.srv = HTTPServer(('127.0.0.1', 0), H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f'http://127.0.0.1:{cls.srv.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        super().tearDownClass()

    def setUp(self):
        self.user = User.objects.create_user('u', password='pw')
        self.client.force_login(self.user)

    def test_incident_lifecycle(self):
        api = MonitoredAPI.objects.create(owner=self.user, name='t', url=self.base + '/bad')
        self.assertFalse(run_check(api).is_success)
        self.assertEqual(Incident.objects.filter(resolved_at__isnull=True).count(), 1)
        api.url = self.base + '/ok'
        run_check(api)
        self.assertEqual(Incident.objects.filter(resolved_at__isnull=True).count(), 0)
        self.assertEqual(api.last_status, 'up')

    def test_all_screens_and_isolation(self):
        r = self.client.post('/apis/add/', {'name': 'x', 'url': self.base + '/ok', 'method': 'GET',
                                            'expected_status': 200, 'timeout_s': 5, 'interval_min': 1,
                                            'is_active': 'on'})
        self.assertEqual(r.status_code, 302)
        api = MonitoredAPI.objects.get()
        for u in ['/dashboard/', '/apis/', '/apis/add/', f'/apis/{api.pk}/', f'/apis/{api.pk}/edit/',
                  f'/apis/{api.pk}/delete/', '/logs/', '/incidents/', '/reports/', '/settings/',
                  '/accounts/password/']:
            self.assertEqual(self.client.get(u).status_code, 200, u)
        other = User.objects.create_user('o', password='pw')
        self.client.force_login(other)
        self.assertEqual(self.client.get(f'/apis/{api.pk}/').status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get('/dashboard/').status_code, 302)
        self.assertEqual(self.client.get('/').status_code, 200)

    def test_rejects_bad_input(self):
        r = self.client.post('/apis/add/', {'name': 'x', 'url': 'ftp://a.com', 'method': 'GET',
                                            'headers': '[1]', 'expected_status': 200,
                                            'timeout_s': 5, 'interval_min': 1})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(MonitoredAPI.objects.count(), 0)


class AlertTests(FlowTests):
    def test_email_on_down_and_recovery_only_once(self):
        from django.core import mail
        from core.models import AlertSettings
        AlertSettings.objects.create(user=self.user, email='me@example.com')
        api = MonitoredAPI.objects.create(owner=self.user, name='t', url=self.base + '/bad')
        run_check(api)
        run_check(api)  # still down: no second email
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('DOWN', mail.outbox[0].subject)
        api.url = self.base + '/ok'
        run_check(api)
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn('RESOLVED', mail.outbox[1].subject)

    def test_no_email_when_disabled_or_blank(self):
        from django.core import mail
        api = MonitoredAPI.objects.create(owner=self.user, name='t', url=self.base + '/bad')
        run_check(api)  # no address configured
        self.assertEqual(len(mail.outbox), 0)

    def test_settings_and_dashboard_data(self):
        r = self.client.post('/settings/', {'email': 'a@b.com', 'notify_down': 'on'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.client.get('/dashboard/data/').json()['stats']['total'], 0)


from django.test import SimpleTestCase, override_settings

from monitoring.netguard import blocked_reason


class NetGuardTests(SimpleTestCase):
    @override_settings(ALLOW_PRIVATE_TARGETS=False)
    def test_blocks_internal_targets(self):
        for u in ('http://127.0.0.1:9001/x', 'http://localhost/', 'http://169.254.169.254/latest/meta-data/',
                  'http://10.0.0.5/', 'http://[::1]/', 'ftp://example.com/'):
            self.assertIsNotNone(blocked_reason(u), u)

    @override_settings(ALLOW_PRIVATE_TARGETS=True)
    def test_dev_allows_local(self):
        self.assertIsNone(blocked_reason('http://127.0.0.1:9001/x'))
