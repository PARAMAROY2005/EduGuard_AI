from django import forms


def flag(label):
    return forms.TypedChoiceField(label=label, choices=[("", "Choose…"), (1, "Yes"), (0, "No")], coerce=int)


class Assessment(forms.Form):
    student_name = forms.CharField(label="Student name or ID", max_length=100)
    admission = forms.FloatField(label="Admission grade (0–200)", min_value=0, max_value=200)
    age = forms.IntegerField(label="Age at enrollment", min_value=1, max_value=100)
    fees = flag("Tuition fees up to date?")
    scholarship = flag("Scholarship holder?")
    debtor = flag("Outstanding debt?")
    enrolled = forms.IntegerField(label="Subjects enrolled", min_value=0, max_value=100)
    approved = forms.IntegerField(label="Subjects passed", min_value=0, max_value=100)
    grade = forms.FloatField(label="Semester average (0–20)", min_value=0, max_value=20)

    def clean(self):
        data = super().clean()
        if data.get("approved", 0) > data.get("enrolled", 100):
            self.add_error("approved", "Passed subjects cannot exceed enrolled subjects.")
        if data.get("enrolled") == 0 and data.get("grade"):
            self.add_error("grade", "Use zero when no subjects were taken.")
        return data

from .models import Guardian, Feedback


class GuardianForm(forms.ModelForm):
    class Meta:
        model = Guardian
        fields = "__all__"
        widgets = {"address": forms.Textarea(attrs={"rows": 2})}

    def clean_student_id(self):
        return self.cleaned_data["student_id"].upper()

    def clean_phone(self):
        import re
        phone = self.cleaned_data["phone"]
        if not re.fullmatch(r"\+?[0-9]{7,15}", phone):
            raise forms.ValidationError("Enter 7 to 15 digits, optionally starting with +.")
        return phone

    def clean_income(self):
        income = self.cleaned_data["income"]
        if income is not None and income < 0:
            raise forms.ValidationError("Enter zero or a positive amount.")
        return income


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ["outcome", "notes", "follow_up"]
        widgets = {"follow_up": forms.DateInput(attrs={"type": "date"}),
                   "notes": forms.Textarea(attrs={"rows": 3})}


class LinkForm(forms.Form):
    guardian = forms.ModelChoiceField(queryset=Guardian.objects.order_by("student_id"),
                                      label="Existing student and guardian")
