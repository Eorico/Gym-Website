"""Form helpers shared by every app (DRY styling and sanitising)."""

from django import forms
from django.utils.html import strip_tags

INPUT_CLASS = "pixel-input"
CHECKBOX_CLASS = "pixel-checkbox"


class PixelFormMixin:
    """Applies the pixel UI classes to every widget and strips HTML from text input."""

    strip_html_fields: tuple[str, ...] = ()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            css = CHECKBOX_CLASS if isinstance(widget, forms.CheckboxInput) else INPUT_CLASS
            widget.attrs["class"] = f"{widget.attrs.get('class', '')} {css}".strip()
            if field.required and not isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("required", True)

    def clean(self):
        cleaned = super().clean()
        for name in self.strip_html_fields:
            if isinstance(cleaned.get(name), str):
                cleaned[name] = strip_tags(cleaned[name]).strip()
        return cleaned


class PixelForm(PixelFormMixin, forms.Form):
    pass


class PixelModelForm(PixelFormMixin, forms.ModelForm):
    pass
