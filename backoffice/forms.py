from django import forms

from accounts.plans import PLAN_CHOICES
from accounts.rbac import Role
from core.forms import PixelForm


class UserFilterForm(PixelForm):
    q = forms.CharField(label="Search", required=False, max_length=100,
                        widget=forms.TextInput(attrs={"placeholder": "Username, email or name", "type": "search"}))
    role = forms.ChoiceField(required=False, choices=[("", "Any role"), *Role.choices])
    plan = forms.ChoiceField(required=False, choices=[("", "Any plan"), *PLAN_CHOICES])
    status = forms.ChoiceField(required=False, choices=[("", "Any status"), ("active", "Active"),
                                                        ("inactive", "Deactivated")])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.pop("required", None)
            field.required = False

    def filters(self) -> dict:
        if not self.is_valid():
            return {}
        return {key: self.cleaned_data.get(key) or "" for key in ("role", "plan", "status")} | {
            "query": (self.cleaned_data.get("q") or "").strip()}


class RoleForm(PixelForm):
    role = forms.ChoiceField(choices=Role.choices)


class PlanForm(PixelForm):
    plan = forms.ChoiceField(choices=PLAN_CHOICES)
