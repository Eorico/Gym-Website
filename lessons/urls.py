from django.urls import path, re_path

from . import views

app_name = "lessons"

urlpatterns = [
    path("", views.LessonIndexView.as_view(), name="index"),
    re_path(r"^progress/(?P<pk>[0-9a-fA-F]{24})/(?P<flag>completed|favorite)/$", views.ToggleProgressView.as_view(), name="toggle"),
    path("<slug:slug>/", views.CategoryView.as_view(), name="category"),
    path("<slug:slug>/<slug:exercise>/", views.ExerciseView.as_view(), name="exercise"),
]
