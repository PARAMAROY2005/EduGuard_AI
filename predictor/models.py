from django.db import models


class Prediction(models.Model):
    guardian = models.ForeignKey("Guardian", null=True, blank=True, on_delete=models.SET_NULL, editable=False)
    student_name = models.CharField(max_length=100)
    probability = models.FloatField()
    risk = models.CharField(max_length=20)
    recommendation = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.student_name
class Guardian(models.Model):
    student_address = models.TextField(max_length=500, blank=True)
    hostel_address = models.TextField(max_length=500, blank=True)
    demo = models.BooleanField(default=False, editable=False)
    student_id = models.CharField("Student ID", unique=True, max_length=40)
    student = models.CharField("Student name", max_length=100)
    residence = models.CharField(max_length=12, choices=[
        ("hostel", "Hosteller"), ("day", "Day scholar"), ("other", "Other")
    ])
    father = models.CharField("Father’s name", max_length=100, blank=True)
    mother = models.CharField("Mother’s name", max_length=100, blank=True)
    siblings = models.PositiveSmallIntegerField("Number of siblings", blank=True, null=True)
    income = models.DecimalField("Annual family income (₹)", decimal_places=2, max_digits=14, blank=True, null=True)
    name = models.CharField("Guardian’s name", max_length=100)
    relationship = models.CharField(max_length=60)
    phone = models.CharField("Guardian phone", max_length=16)
    address = models.TextField("Guardian address", blank=True, max_length=500)
    contact_allowed = models.BooleanField("Guardian contact is authorised", default=False)

    def __str__(self):
        return f"{self.student_id} · {self.student}"


class Feedback(models.Model):
    prediction = models.ForeignKey(Prediction, related_name="feedback", on_delete=models.CASCADE)
    author = models.ForeignKey("auth.User", on_delete=models.SET_NULL, null=True)
    outcome = models.CharField(max_length=30, choices=[
        ("review", "Student review"), ("reached", "Guardian reached"),
        ("missed", "No answer"), ("plan", "Support planned"), ("closed", "Resolved")
    ])
    notes = models.TextField("Feedback and next steps", max_length=1500)
    follow_up = models.DateField("Next review date", blank=True, null=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created", "-pk"]
