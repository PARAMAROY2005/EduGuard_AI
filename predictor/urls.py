from .analytics import analytics
from django.urls import path
from . import views

urlpatterns = [
    path("analytics/", analytics, name="analytics"),
    path("result/<int:pk>/guardian/<str:action>/", views.legacy_contact),
    path("students/", views.directory, name="directory"),
    path("students/<int:pk>/", views.profile, name="profile"),
    path("result/<int:pk>/guardian/", views.guardian, name="guardian"),
    path("result/<int:pk>/", views.result, name="result"),
    path("", views.home, name="home"),
    path("predict/", views.predict, name="predict"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
