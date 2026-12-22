from django.core.exceptions import PermissionDenied
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import Guardian
from .forms import FeedbackForm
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
from functools import lru_cache


@lru_cache(maxsize=1)
def prediction_model():
    import joblib
    return joblib.load(settings.BASE_DIR / "models/dropout_model.pkl")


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


@never_cache
@staff_member_required
def predict(request):
    form = Assessment(request.POST if request.method == "POST" else None)
    students = None
    if request.user.has_perm("predictor.view_guardian"):
        students = Guardian.objects.order_by("demo", "student_id").values("student_id", "student")
        if not form.is_bound:
            form.initial["student_name"] = request.GET.get("student", "")[:40]
    if form.is_valid():
        values = form.cleaned_data
        name = values["student_name"]
        contact = None
        if students is not None:
            contact = Guardian.objects.filter(student_id=name.upper()).first()
            if not contact and Guardian.objects.exists() and not request.POST.get("unregistered"):
                form.add_error("student_name", "Select a registered ID or tick the option to predict without a contact.")
                return render(request, "predict.html", {"form":form, "students":students}, status=400)
        admission, age, fees, scholarship, debtor, enrolled, approved, grade = (
            values[key] for key in ("admission", "age", "fees", "scholarship", "debtor", "enrolled", "approved", "grade")
        )

        import pandas as pd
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
            prediction_model().predict_proba(data)[0][1] * 100, 2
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
            student_name=contact.student_id if contact else name,
            guardian=contact,
            probability=probability,
            risk=risk,
            recommendation=recommendation
        )

        return redirect("result", pk=record.pk)

    return render(request, "predict.html", {"form": form, "students": students}, status=400 if form.is_bound else 200)


@never_cache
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

@never_cache
@staff_member_required
def directory(request):
    if not request.user.has_perm("predictor.view_guardian"):
        raise PermissionDenied
    query = request.GET.get("q", "").strip()[:100]
    students = Guardian.objects.order_by("demo", "student_id")
    if query:
        students = students.filter(Q(student_id__icontains=query) | Q(student__icontains=query))
    return render(request, "directory.html", {
        "q": query, "students": Paginator(students, 12).get_page(request.GET.get("page"))
    })


@never_cache
@staff_member_required
def profile(request, pk):
    if not request.user.has_perm("predictor.view_guardian"):
        raise PermissionDenied
    g = get_object_or_404(Guardian, pk=pk)
    return render(request, "profile.html", {"g": g})


@never_cache
@staff_member_required
@require_http_methods(["GET", "POST"])
def guardian(request, pk):
    user = request.user
    if not user.has_perm("predictor.view_guardian"):
        raise PermissionDenied
    r = get_object_or_404(Prediction.objects.select_related("guardian"), pk=pk)
    g = r.guardian
    data = request.POST if request.method == "POST" else None
    context = {"r": r, "g": g}
    if data is not None and (not g or not user.has_perm("predictor.add_feedback")):
        raise PermissionDenied
    if g and user.has_perm("predictor.add_feedback"):
        form = FeedbackForm(data)
        if form.is_valid():
            if data.get("original") != str(g.pk):
                form.add_error(None, "The contact changed. Reload the page before saving.")
            else:
                note = form.save(commit=False)
                note.author = user
                note.prediction = r
                note.save()
                return redirect("guardian", pk=pk)
        context["feedback_form"] = form
    if user.has_perm("predictor.view_feedback"):
        context["entries"] = r.feedback.select_related("author")
    return render(request, "guardian.html", context)


@staff_member_required
def legacy_contact(request, pk, action):
    return redirect("directory")
