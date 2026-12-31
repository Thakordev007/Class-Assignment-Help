from django import forms
from django.core.validators import FileExtensionValidator
from django.utils import timezone

from accounts.forms import BootstrapMixin

from .models import Order

MAX_UPLOAD_MB = 10


class OrderForm(BootstrapMixin, forms.ModelForm):
    attachment = forms.FileField(
        required=False,
        label="Attachment (optional)",
        validators=[FileExtensionValidator(["pdf", "doc", "docx", "txt", "zip", "png", "jpg", "jpeg"])],
        help_text=f"PDF, Word, text, zip or image. Max {MAX_UPLOAD_MB} MB.",
    )

    class Meta:
        model = Order
        fields = ("title", "subject", "requirements", "deadline", "attachment")
        widgets = {
            "deadline": forms.DateInput(attrs={"type": "date"}),
            "requirements": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_deadline(self):
        deadline = self.cleaned_data["deadline"]
        if deadline < timezone.localdate():
            raise forms.ValidationError("Deadline cannot be in the past.")
        return deadline

    def clean_attachment(self):
        file = self.cleaned_data.get("attachment")
        if file and file.size > MAX_UPLOAD_MB * 1024 * 1024:
            raise forms.ValidationError(f"File is too large (max {MAX_UPLOAD_MB} MB).")
        return file