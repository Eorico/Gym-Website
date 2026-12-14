from django import forms

from core.forms import PixelModelForm

from .models import ContactMessage


class ContactForm(PixelModelForm):
    strip_html_fields = ("name", "message")

    class Meta:
        model = ContactMessage
        fields = ("name", "email", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 4, "maxlength": 2000})}
