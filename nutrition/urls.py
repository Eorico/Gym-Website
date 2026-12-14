from django.urls import path

from . import views

app_name = "nutrition"

urlpatterns = [
    path("", views.PlannerView.as_view(), name="planner"),
    path("entries/<int:pk>/delete/", views.EntryDeleteView.as_view(), name="entry_delete"),
    path("foods/<int:pk>/delete/", views.FoodDeleteView.as_view(), name="food_delete"),
]
