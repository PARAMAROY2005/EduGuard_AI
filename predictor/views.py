from django.shortcuts import redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib import admin
from .forms import Assessment

admin.site.login_template = "signin.html"
admin.site.site_header = "EduGuard AI"

from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.conf import settings
from .models import Prediction
import pandas as pd
import joblib


model = joblib.load(
    settings.BASE_DIR / "models/dropout_model.pkl"
)

features = [
    "Admission grade",
    "Age at enrollment",
    "Tuition fees up to date",
    "Scholarship holder",
    "Debtor",
    "Curricular units 1st sem (enrolled)",
    "Curricular units 1st sem (approved)",
    "Curricular units 1st sem (grade)"
]


def home(request):
    return render(request, "home.html")


@staff_member_required
def predict(request):
    form = Assessment(request.POST if request.method == "POST" else None)
    if form.is_valid():
        values = form.cleaned_data
        name = values["student_name"]
        admission, age, fees, scholarship, debtor, enrolled, approved, grade = (
            values[key] for key in ("admission", "age", "fees", "scholarship", "debtor", "enrolled", "approved", "grade")
        )

        data = pd.DataFrame([[
            admission,
            age,
            fees,
            scholarship,
            debtor,
            enrolled,
            approved,
            grade
        ]], columns=features)

        probability = round(
            model.predict_proba(data)[0][1] * 100, 2
        )

        if probability >= 70:
            risk = "High"
        elif probability >= 30:
            risk = "Medium"
        else:
            risk = "Low"

        suggestions = []

        if grade < 10 or approved < enrolled / 2:
            suggestions.append(
                "Provide academic counselling and extra classes."
            )

        if fees == 0 or debtor == 1:
            suggestions.append(
                "Discuss financial assistance and fee support."
            )

        if risk == "High":
            suggestions.append(
                "Arrange an individual counsellor meeting."
            )

        if not suggestions:
            suggestions.append(
                "Continue regular academic monitoring."
            )

        recommendation = " ".join(suggestions)

        record = Prediction.objects.create(
            student_name=name,
            probability=probability,
            risk=risk,
            recommendation=recommendation
        )

        return redirect("result", pk=record.pk)

    return render(request, "predict.html", {"form": form}, status=400 if form.is_bound else 200)


@staff_member_required
def result(request, pk):
    return render(request, "result.html", {"r": get_object_or_404(Prediction, pk=pk)})


@staff_member_required
def dashboard(request):
    records = Prediction.objects.all().order_by("-created_at")

    context = {
        "records": Paginator(records, 20).get_page(request.GET.get("page")),
        "total": records.count(),
        "high": records.filter(risk="High").count(),
        "medium": records.filter(risk="Medium").count(),
        "low": records.filter(risk="Low").count()
    }

    return render(request, "dashboard.html", context)