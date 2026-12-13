from django.conf import settings
from django.db import models

# models for the study space app
# Folder model to represent a folder in the study space
# foreign key to the user model to associate the folder with a specific user
# on_delete=models.CASCADE to delete the folder when the user is deleted
# related_name="study_folders" to allow reverse lookup of folders for a user

class Folder(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="study_folders"
    )

    name = models.CharField(max_length=100)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.user.username}"


# Document model to represent a document in the study space
# foreign key to the user model to associate the document with a specific user
# foreign key to the folder model to associate the document with a specific folder
# null=True, blank=True to allow documents to be created without a folder
class Document(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="study_documents"
    )

    folder = models.ForeignKey(
        Folder,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="documents"
    )

    title = models.CharField(max_length=200)

    file = models.FileField(upload_to="studyspace/pdfs/")

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title