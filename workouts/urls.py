from django.urls import path

from . import views

app_name = "workouts"

urlpatterns = [
    path("", views.WorkoutListView.as_view(), name="list"),
    path("new/", views.WorkoutCreateView.as_view(), name="create"),
    path("<oid:pk>/", views.WorkoutDetailView.as_view(), name="detail"),
    path("<oid:pk>/edit/", views.WorkoutUpdateView.as_view(), name="update"),
    path("<oid:pk>/delete/", views.WorkoutDeleteView.as_view(), name="delete"),
    path("items/<oid:pk>/toggle/", views.ItemToggleView.as_view(), name="item_toggle"),
    path("items/<oid:pk>/delete/", views.ItemDeleteView.as_view(), name="item_delete"),
    path("from-lesson/<oid:exercise_id>/", views.AddFromLessonView.as_view(), name="add_from_lesson"),
]
