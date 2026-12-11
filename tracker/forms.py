from django import forms

from .models import Submission


class SubmissionForm(forms.ModelForm):
    """Proof toward one option: a file, a note, or both.

    File type and size are checked by the model field's validators.
    """

    class Meta:
        model = Submission
        fields = ("file", "note")

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get("file") and not cleaned.get("note", "").strip():
            raise forms.ValidationError("Add a file, a note, or both.")
        return cleaned
