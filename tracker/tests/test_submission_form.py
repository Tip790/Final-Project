from django.core.files.uploadedfile import SimpleUploadedFile

from tracker.forms import SubmissionForm
from tracker.models import MAX_UPLOAD_BYTES


def upload(name="proof.pdf", size=100):
    return SimpleUploadedFile(name, b"x" * size)


def form_for(note="", file=None):
    files = {"file": file} if file else {}
    return SubmissionForm(data={"note": note}, files=files)


def test_requires_a_file_or_a_note(db):
    form = form_for()
    assert not form.is_valid()
    assert form.non_field_errors() == ["Add a file, a note, or both."]

    assert not form_for(note="   ").is_valid()


def test_note_only_file_only_and_both_are_accepted(db):
    assert form_for(note="Took it in Fall 2025.").is_valid()
    assert form_for(file=upload()).is_valid()
    assert form_for(note="Schedule attached.", file=upload()).is_valid()


def test_allowed_file_types(db):
    for name in ("a.pdf", "b.png", "c.jpg", "d.jpeg", "E.PDF"):
        assert form_for(file=upload(name)).is_valid(), name
    for name in ("a.docx", "b.exe", "c.gif", "noextension"):
        form = form_for(file=upload(name))
        assert not form.is_valid(), name
        assert "file" in form.errors


def test_files_over_5_mb_are_rejected(db):
    assert form_for(file=upload(size=MAX_UPLOAD_BYTES)).is_valid()

    form = form_for(file=upload(size=MAX_UPLOAD_BYTES + 1))
    assert not form.is_valid()
    assert form.errors["file"] == ["Files must be 5 MB or smaller."]
