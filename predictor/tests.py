from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Prediction

class PredictionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='tester', password='test-only-password', is_staff=True)
        self.data = dict(student_name='Demo', admission=110, age=22, fees=0, scholarship=0, debtor=1, enrolled=6, approved=1, grade=5)

    def test_anonymous_access(self):
        for path in ['/predict/', '/dashboard/']:
            self.assertEqual(self.client.get(path).status_code, 302)

    def test_prediction_and_dashboard(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get('/predict/').status_code, 200)
        response = self.client.post('/predict/', self.data, follow=True)
        self.assertEqual(response.status_code, 200)
        record = Prediction.objects.get()
        self.assertEqual(record.risk, 'High')
        self.assertContains(self.client.get('/dashboard/'), 'Demo')

    def test_invalid_input(self):
        self.client.force_login(self.user)
        self.data['age'] = 'bad'
        self.assertEqual(self.client.post('/predict/', self.data).status_code, 400)
        self.assertEqual(Prediction.objects.count(), 0)

    def test_signin(self):
        self.assertContains(self.client.get("/admin/login/"), "Staff sign in")
        response = self.client.post("/admin/login/", dict(username="tester", password="test-only-password", next="/predict/"))
        self.assertRedirects(response, "/predict/")

    def test_refresh_and_privacy(self):
        self.client.force_login(self.user)
        response = self.client.post("/predict/", self.data)
        for _ in range(2):
            self.assertContains(self.client.get(response.url), "Demo")
        self.assertEqual(Prediction.objects.count(), 1)
        self.client.logout()
        self.assertEqual(self.client.get(response.url).status_code, 302)

    def test_invalid_ranges(self):
        self.client.force_login(self.user)
        for invalid in (dict(approved=7), dict(grade="nan"), dict(fees=3), dict(age=0)):
            self.assertContains(self.client.post("/predict/", self.data | invalid), "Demo", status_code=400)
        self.assertFalse(Prediction.objects.exists())

    def test_staff_login_round_trip(self):
        from django.test import Client
        client = Client(enforce_csrf_checks=True)
        page = client.get("/dashboard/", follow=True)
        self.assertContains(page, "Staff sign in")
        data = dict(username="tester", password="test-only-password",
                    csrfmiddlewaretoken=client.cookies["csrftoken"].value, next="/dashboard/")
        self.assertContains(client.post("/admin/login/", data | {"password": "incorrect"}), "Sign-in failed")
        self.assertRedirects(client.post("/admin/login/", data), "/dashboard/")
        client.post("/admin/logout/", {"csrfmiddlewaretoken": client.cookies["csrftoken"].value})
        self.assertEqual(client.get("/dashboard/").status_code, 302)
