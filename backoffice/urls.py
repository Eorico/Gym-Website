from django.urls import path

from . import views

app_name = "backoffice"

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),
    path("users/", views.UserListView.as_view(), name="users"),
    path("users/<oid:pk>/", views.UserDetailView.as_view(), name="user"),
    path("users/<oid:pk>/sprite.png", views.UserSpriteView.as_view(), name="sprite"),
    path("subscriptions/", views.SubscriptionsView.as_view(), name="subscriptions"),
]
