import json
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from .models import Prediction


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
    report = json.loads((settings.BASE_DIR / "predictor/evaluation.json").read_text())
    return render(request, "analytics.html", {
        "report": report, "totals": totals,
        "months": [[day.strftime("%b %Y"), counts] for day, counts in months.items()],
    })
