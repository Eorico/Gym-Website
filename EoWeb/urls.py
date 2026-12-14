"""Root URL configuration for GYM PREDATOR."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("app/lessons/", include("lessons.urls")),
    path("app/training/", include("training.urls")),
    path("app/workouts/", include("workouts.urls")),
    path("app/nutrition/", include("nutrition.urls")),
    path("manage/", include("backoffice.urls")),
    path("", include("pages.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "pages.views.page_not_found"
handler403 = "pages.views.permission_denied"
handler500 = "pages.views.server_error"
