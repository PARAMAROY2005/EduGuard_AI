from django.urls import path
from . import views

urlpatterns = [
    path("result/<int:pk>/guardian/", views.guardian, name="guardian"),
    path("result/<int:pk>/guardian/<str:action>/", views.guardian, name="guardian_action"),
    path("result/<int:pk>/", views.result, name="result"),
    path("", views.home, name="home"),
    path("predict/", views.predict, name="predict"),
    path("dashboard/", views.dashboard, name="dashboard"),
]