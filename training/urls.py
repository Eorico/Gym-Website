from django.urls import path

from . import views

app_name = "training"

urlpatterns = [
    path("", views.PlanListView.as_view(), name="list"),
    path("new/", views.PlanCreateView.as_view(), name="create"),
    path("<oid:pk>/", views.PlanDetailView.as_view(), name="detail"),
    path("<oid:pk>/edit/", views.PlanUpdateView.as_view(), name="update"),
    path("<oid:pk>/delete/", views.PlanDeleteView.as_view(), name="delete"),
    path("days/<oid:pk>/delete/", views.DayDeleteView.as_view(), name="day_delete"),
]
