from django import forms

from .models import RequirementOption, Submission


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


class StaffCreditForm(forms.Form):
    """Credit added by staff on a student's behalf: an option and a required note."""

    option = forms.ModelChoiceField(
        queryset=RequirementOption.objects.select_related("requirement")
    )
    note = forms.CharField(widget=forms.Textarea)
