from django.contrib.auth import get_user_model
from django.test import TestCase
from .models import Prediction


class AnalyticsTests(TestCase):
    def test_access(self):
        self.assertEqual(self.client.get("/analytics/").status_code, 302)
        self.client.force_login(get_user_model().objects.create_user("visitor"))
        self.assertEqual(self.client.get("/analytics/").status_code, 302)

    def test_staff_aggregates(self):
        self.client.force_login(get_user_model().objects.create_user("staff", is_staff=True))
        self.assertEqual(self.client.get("/analytics/").context["totals"], [0, 0, 0])
        Prediction.objects.create(student_name="Private Example", probability=.8, risk="High")
        response = self.client.get("/analytics/")
        self.assertNotContains(response, "Private Example")
        self.assertEqual(response.context["months"][-1][1], [0, 0, 1])
        self.assertIn("no-store", response["Cache-Control"])
