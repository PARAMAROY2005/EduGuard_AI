from django.test import TestCase
from django.contrib.auth.models import User
from django.core.management import call_command
from .models import Prediction, Guardian, Feedback


class DirectoryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("lead", is_staff=True, is_superuser=True)
        self.client.force_login(self.user)
        self.g = Guardian.objects.create(student_id="TEST1", student="Demo", residence="hostel",
            name="Parent", phone="+12025550123", relationship="Mother", contact_allowed=True)
        self.data = dict(student_name="test1", admission=110, age=22, fees=0,
                         scholarship=0, debtor=1, enrolled=6, approved=1, grade=5)

    def test_lookup(self):
        self.assertContains(self.client.get("/students/?q=dem"), "TEST1")
        self.assertContains(self.client.get("/predict/?student=TEST1"),'value="TEST1"')
        self.client.post("/predict/",self.data)
        record = Prediction.objects.get()
        self.assertEqual(record.guardian,self.g)
        url=f"/result/{record.pk}/guardian/"
        self.assertContains(self.client.get(f"/result/{record.pk}/"), "tel:+12025550123")
        for risk in ("High","Medium","Low"):
            record.risk=risk
            record.save()
            response=self.client.get(url)
            self.assertContains(response,"tel:+12025550123")
            self.assertContains(response,"sms:+12025550123")
        self.client.post(url,dict(original=self.g.pk,outcome="reached",notes="Follow up"))
        self.assertEqual(Feedback.objects.get().author,self.user)
        self.assertContains(self.client.get(url),"Follow up")
        self.g.contact_allowed=False
        self.g.save()
        self.assertNotContains(self.client.get(url),"tel:")

    def test_demo(self):
        for i in range(2):
            call_command("load_students","--demo")
        self.assertEqual(Guardian.objects.count(),25)
        g=Guardian.objects.get(student_id="DEMO-001")
        page=self.client.get(f"/students/{g.pk}/")
        self.assertContains(page,"Demo Hall")
        self.assertNotContains(page,"tel:")
        self.assertContains(page,"Fictional record")

    def test_private(self):
        self.client.force_login(User.objects.create_user("helper",is_staff=True))
        for url in ("/students/",f"/students/{self.g.pk}/"):
            self.assertEqual(self.client.get(url).status_code,403)
        self.assertNotContains(self.client.get("/predict/"),"TEST1")

    def test_no_name_matching(self):
        response=self.client.post("/predict/", self.data|dict(student_name="Demo"))
        self.assertEqual(response.status_code,400)
        self.assertFalse(Prediction.objects.exists())
