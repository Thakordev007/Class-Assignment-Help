import re

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Customer


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs.setdefault("class", css)


class RegisterForm(BootstrapMixin, UserCreationForm):
    class Meta:
        model = Customer
        fields = ("name", "email", "contact_number")

    def clean_contact_number(self):
        number = self.cleaned_data["contact_number"].strip()
        if not re.fullmatch(r"\+?\d{10,15}", number):
            raise forms.ValidationError("Enter a valid contact number (10 to 15 digits).")
        return number


class LoginForm(BootstrapMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Email"
        self.fields["username"].widget = forms.EmailInput(attrs={"autofocus": True, "class": "form-control"})