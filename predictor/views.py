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
    if request.method == "POST":

        try:
            name = request.POST["student_name"].strip()
            admission = float(request.POST["admission"])
            age = int(request.POST["age"])
            fees = int(request.POST["fees"])
            scholarship = int(request.POST["scholarship"])
            debtor = int(request.POST["debtor"])
            enrolled = int(request.POST["enrolled"])
            approved = int(request.POST["approved"])
            grade = float(request.POST["grade"])
    
        except (KeyError, ValueError, OverflowError):
            return render(request, "predict.html", {"error": "Please enter valid student information."}, status=400)

        if not (
            0 < len(name) <= 100
            and 0 <= admission <= 200
            and 0 < age <= 100
            and fees in [0, 1]
            and scholarship in [0, 1]
            and debtor in [0, 1]
            and 0 <= approved <= enrolled
            and 0 <= grade <= 20
        ):
            return render(request, "predict.html", {
                "error": "Please enter valid student information."
            })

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

        Prediction.objects.create(
            student_name=name,
            probability=probability,
            risk=risk,
            recommendation=recommendation
        )

        return render(request, "result.html", {
            "name": name,
            "probability": probability,
            "risk": risk,
            "recommendation": recommendation
        })

    return render(request, "predict.html")


@staff_member_required
def dashboard(request):
    records = Prediction.objects.all().order_by("-created_at")

    context = {
        "records": records,
        "total": records.count(),
        "high": records.filter(risk="High").count(),
        "medium": records.filter(risk="Medium").count(),
        "low": records.filter(risk="Low").count()
    }

    return render(request, "dashboard.html", context)