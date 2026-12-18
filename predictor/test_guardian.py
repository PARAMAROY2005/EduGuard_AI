from django.test import TestCase
from django.contrib.auth.models import User, Permission
from .models import Prediction, Guardian, Feedback


class GuardianTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user("helper", is_staff=True)
        self.admin = User.objects.create_user("lead", is_staff=True, is_superuser=True)
        self.client.force_login(self.admin)
        self.r = Prediction.objects.create(student_name="Demo", risk="High", probability=85)
        self.url = f"/result/{self.r.pk}/guardian/"
        self.details = dict(student="Demo", student_id="de12", residence="hostel",
                            name="Parent", phone="+12025550123", relationship="Mother")

    def test_contact_and_feedback(self):
        self.assertContains(self.client.get(self.url), "Priority review")
        self.assertRedirects(self.client.post(self.url+"new/", self.details), self.url)
        g = Guardian.objects.get()
        self.assertNotContains(self.client.get(self.url), "tel:")
        self.assertRedirects(self.client.post(self.url+"edit/", self.details | dict(contact_allowed="on")), self.url)
        for risk in ("Low", "Medium", "High"):
            self.r.risk = risk
            self.r.save(update_fields=["risk"])
            self.assertContains(self.client.get(self.url), "tel:+12025550123")
        self.assertRedirects(self.client.post(self.url, dict(original=g.pk, outcome="reached", notes="Follow up",follow_up="2030-01-05")), self.url)
        self.assertContains(self.client.get(self.url), "Follow up")
        self.assertEqual(Feedback.objects.get().author,self.admin)
        self.assertRedirects(self.client.post(self.url+"unlink/",dict(original=g.pk)),self.url)
        self.assertNotContains(self.client.get(self.url), "tel:")
        self.assertRedirects(self.client.post(self.url+"link/",dict(guardian=g.pk)),self.url)
        self.assertEqual(Guardian.objects.count(),1)

    def test_private(self):
        self.client.post(self.url+"new/",self.details)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(self.url).status_code,403)
        self.assertEqual(self.client.post(self.url,{}).status_code,403)
        self.assertNotContains(self.client.get("/dashboard/"),self.details["phone"])
        self.staff.user_permissions.add(Permission.objects.get(codename="view_guardian"))
        self.assertEqual(self.client.get(self.url).status_code,200)
        self.assertEqual(self.client.post(self.url+"edit/",self.details).status_code,403)
        self.assertEqual(self.client.post(self.url,{}).status_code,403)

    def test_invalid(self):
        for extra in (dict(phone="tel:123"),dict(income=-5),dict(siblings=-1)):
            self.client.post(self.url+"new/",self.details | extra)
        self.assertFalse(Guardian.objects.exists())

