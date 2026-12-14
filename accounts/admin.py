from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "display_name", "plan", "plan_started_at", "created_at")
    list_filter = ("plan",)
    search_fields = ("user__username", "user__email", "display_name")
    raw_id_fields = ("user",)
