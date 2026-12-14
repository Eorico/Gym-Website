from django.urls import path

from . import views

app_name = "workouts"

urlpatterns = [
    path("", views.WorkoutListView.as_view(), name="list"),
    path("new/", views.WorkoutCreateView.as_view(), name="create"),
    path("<int:pk>/", views.WorkoutDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.WorkoutUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", views.WorkoutDeleteView.as_view(), name="delete"),
    path("items/<int:pk>/toggle/", views.ItemToggleView.as_view(), name="item_toggle"),
    path("items/<int:pk>/delete/", views.ItemDeleteView.as_view(), name="item_delete"),
    path("from-lesson/<int:exercise_id>/", views.AddFromLessonView.as_view(), name="add_from_lesson"),
]
