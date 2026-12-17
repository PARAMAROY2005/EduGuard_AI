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
        response = self.client.post('/predict/', self.data)
        self.assertEqual(response.status_code, 200)
        record = Prediction.objects.get()
        self.assertEqual(record.risk, 'High')
        self.assertContains(self.client.get('/dashboard/'), 'Demo')

    def test_invalid_input(self):
        self.client.force_login(self.user)
        self.data['age'] = 'bad'
        self.assertEqual(self.client.post('/predict/', self.data).status_code, 400)
        self.assertEqual(Prediction.objects.count(), 0)
