from functools import lru_cache
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from .models import Prediction


@lru_cache(maxsize=1)
def dropout_groups():
    """Aggregate completed outcomes once per worker without exposing student rows."""
    import pandas as pd
    frame = pd.read_csv(settings.BASE_DIR / "data/data.csv", sep=";").drop_duplicates().dropna()
    frame.columns = frame.columns.str.strip()
    known = frame[frame.Target.isin(["Graduate", "Dropout"])]
    dropped = known.Target.eq("Dropout")
    charts = []

    def group(title, column, boundaries, labels):
        bands = pd.cut(known[column], [-float("inf"), *boundaries, float("inf")],
                       labels=labels, right=False)
        counts = dropped.groupby(bands, observed=False).agg(["sum", "size"])
        rows = [[str(label), int(n), int(total)] for label, (n, total) in counts.iterrows() if total]
        charts.append({"title": title, "rows": rows})

    group("Admission grade", "Admission grade", [110, 120, 130, 140],
          ["Below 110", "110 to under 120", "120 to under 130", "130 to under 140", "140 and above"])
    group("Age at enrollment", "Age at enrollment", [19, 21, 25, 30],
          ["Under 19", "19–20", "21–24", "25–29", "30 and above"])
    group("Subjects enrolled", "Curricular units 1st sem (enrolled)", [1, 5, 6, 7, 8],
          ["0", "1–4", "5", "6", "7", "8 or more"])
    group("Subjects passed", "Curricular units 1st sem (approved)", [1, 3, 5, 6, 7],
          ["0", "1–2", "3–4", "5", "6", "7 or more"])
    group("First-semester average", "Curricular units 1st sem (grade)", [10, 12, 14],
          ["Below 10", "10 to under 12", "12 to under 14", "14 and above"])
    group("Scholarship status", "Scholarship holder", [1], ["No scholarship", "Scholarship holder"])
    group("Tuition payments", "Tuition fees up to date", [1], ["Overdue", "Up to date"])
    group("Outstanding debt", "Debtor", [1], ["No outstanding debt", "Has outstanding debt"])
    return {"charts": charts, "total": len(known), "dropped": int(dropped.sum())}


@staff_member_required
@never_cache
def analytics(request):
    today = timezone.localdate()
    months = {}
    for offset in reversed(range(12)):
        year, index = divmod(today.year * 12 + today.month - 1 - offset, 12)
        months[today.replace(year=year, month=index+1, day=1)] = [0, 0, 0]
    levels = ["Low", "Medium", "High"]
    totals = [0, 0, 0]
    rows = Prediction.objects.annotate(month=TruncMonth("created_at")).values(
        "month", "risk").annotate(n=Count("pk")).order_by()
    for row in rows:
        if row["risk"] in levels:
            index = levels.index(row["risk"])
            totals[index] += row["n"]
            if row["month"].date() in months:
                months[row["month"].date()][index] += row["n"]
    return render(request, "analytics.html", {
        "report": dropout_groups(), "totals": totals,
        "months": [[day.strftime("%b %Y"), counts] for day, counts in months.items()],
    })
