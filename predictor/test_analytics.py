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

    def test_observed_groups(self):
        from .analytics import dropout_groups
        report = dropout_groups()
        self.assertEqual(len(report["charts"]), 8)
        self.assertEqual((report["total"], report["dropped"]), (3630, 1421))
        for chart in report["charts"]:
            self.assertEqual(sum(row[1] for row in chart["rows"]), report["dropped"])
            self.assertEqual(sum(row[2] for row in chart["rows"]), report["total"])
