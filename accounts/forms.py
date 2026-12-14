from django import forms
from django.contrib.auth import get_user_model, password_validation
from django.contrib.auth.forms import PasswordChangeForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.validators import MinLengthValidator

from core.forms import PixelForm, PixelFormMixin


class LoginForm(PixelForm):
    identifier = forms.CharField(label="Username or email", max_length=254,
                                 widget=forms.TextInput(attrs={"autocomplete": "username", "autofocus": True}))
    password = forms.CharField(label="Password", strip=False,
                               widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))
    remember = forms.BooleanField(label="Keep me signed in", required=False)


class SignupForm(PixelForm):
    strip_html_fields = ("display_name",)

    username = forms.CharField(max_length=30, validators=[UnicodeUsernameValidator(), MinLengthValidator(3)],
                               help_text="3-30 characters: letters, digits and @/./+/-/_ only.",
                               widget=forms.TextInput(attrs={"autocomplete": "username", "autofocus": True}))
    display_name = forms.CharField(label="Display name", max_length=60, required=False,
                                   widget=forms.TextInput(attrs={"autocomplete": "nickname"}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    password1 = forms.CharField(label="Password", strip=False,
                                widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))
    password2 = forms.CharField(label="Confirm password", strip=False,
                                widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))

    def clean(self):
        cleaned = super().clean()
        password1, password2 = cleaned.get("password1"), cleaned.get("password2")
        if password1 and password2 and password1 != password2:
            self.add_error("password2", "The two passwords do not match.")
        elif password1:
            candidate = get_user_model()(username=cleaned.get("username", ""), email=cleaned.get("email", ""))
            try:
                password_validation.validate_password(password1, candidate)
            except forms.ValidationError as error:
                self.add_error("password1", error)
        return cleaned


class ProfileForm(PixelForm):
    strip_html_fields = ("display_name",)

    display_name = forms.CharField(label="Display name", max_length=60, required=False)
    email = forms.EmailField()


class AvatarForm(PixelForm):
    avatar = forms.FileField(label="Upload a picture",
                             help_text="JPG, PNG, GIF or WEBP up to 2 MB. It will be turned into 32x32 pixel art.",
                             widget=forms.ClearableFileInput(attrs={"accept": "image/png,image/jpeg,image/gif,image/webp"}))


class PixelPasswordResetForm(PixelFormMixin, PasswordResetForm):
    pass


class PixelSetPasswordForm(PixelFormMixin, SetPasswordForm):
    pass


class PixelPasswordChangeForm(PixelFormMixin, PasswordChangeForm):
    pass
