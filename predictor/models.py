from django.db import models


class Prediction(models.Model):
    student_name = models.CharField(max_length=100)
    probability = models.FloatField()
    risk = models.CharField(max_length=20)
    recommendation = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.student_name