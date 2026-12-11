from django.db import transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import Submission


@receiver(post_delete, sender=Submission)
def delete_submission_file(sender, instance, **kwargs):
    """Remove a deleted submission's file from storage once the delete commits.

    Runs for every way a submission is deleted, including a student's
    CASCADE delete and the admin's bulk "delete selected" action.
    """
    if instance.file:
        file = instance.file
        transaction.on_commit(lambda: file.storage.delete(file.name))
