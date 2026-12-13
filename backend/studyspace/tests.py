from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Folder,Document
User=get_user_model()
# FolderModelTest is a test case class that tests the Folder model's functionality, including folder creation, multiple folders per user, and string representation.
class FolderModelTest(TestCase):
  def setUp(self):
    self.user=User.objects.create_user(
      username="sumit",
      password="test123"
    )
  # Checks whether a folder is created correctly.
  def test_folder_creation(self):
    folder=Folder.objects.create(
      user=self.user,
      name="OOP Concepts"
    )
    self.assertEqual(folder.name,"OOP Concepts")
    self.assertEqual(folder.user,self.user)
  # Checks multiple folders per user.
  def test_user_can_have_multiple_folders(self):
    Folder.objects.create(user=self.user,name="OOP Concepts")
    Folder.objects.create(user=self.user,name="Data Structures")
    self.assertEqual(Folder.objects.filter(user=self.user).count(),2)
  # Checks the model's string representation.
  def test_folder_str_representation(self):
    folder=Folder.objects.create(user=self.user,name="OOP Concepts")
    self.assertEqual(str(folder), "OOP Concepts - sumit")



 # DocumentModelTest is a test case class that tests the Document model's functionality, including document creation, folder association, and behavior when a folder is deleted.
class DocumentsModelTest(TestCase):
  # Set up the test environment before each test method.
  def setUp(self):
    self.user=User.objects.create_user(
      username="sumit",
      password="test123"
    )

    self.folder=Folder.objects.create(
      user=self.user,
      name="OOP Concepts"
    )

  # Checks that a document can be created correctly with the specified attributes, including title, user, folder, and file.
  def test_document_creation(self):
    pdf=SimpleUploadedFile(
      "test.pdf",
      b"file_content",
      content_type="application/pdf"
    )

    document=Document.objects.create(
      user=self.user,
      folder=self.folder,
      title="OOP Basics",
      file=pdf
    )

    self.assertEqual(document.title,"OOP Basics")
    self.assertEqual(document.user,self.user)
    self.assertEqual(document.folder,self.folder)

  # Checks that a document can be created without being associated with a folder.
  def test_document_without_folder(self):

    pdf=SimpleUploadedFile(
      "notes.pdf",
      b"Dummy content of the PDF file",
      content_type="application/pdf"
    )

    document=Document.objects.create(
      user=self.user,
      title="General Notes",
      file=pdf
    )

    self.assertIsNone(document.folder)

  # Checks that when a folder is deleted, the associated documents are not deleted but their folder reference is set to None.
  def test_folder_deletion_keeps_document(self):

    pdf = SimpleUploadedFile(
      "notes.pdf",
      b"Dummy content of the PDF file",
      content_type="application/pdf"
    )

    document=Document.objects.create(
      user=self.user,
      folder=self.folder,
      title="OOP Basics notes",
      file=pdf
    )

    self.folder.delete()
    document.refresh_from_db()

    self.assertIsNone(document.folder)



# Automated tests for the studyspace app's API endpoints, ensuring that folder and document management functionalities work as expected, including authentication, authorization, and CRUD operations.
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile

class StudySpaceSecurityTest(APITestCase):

    def setUp(self):
        self.student1 = User.objects.create_user(
            username="student1",
            password="test12345",
            role="student"
        )

        self.student2 = User.objects.create_user(
            username="student2",
            password="test12345",
            role="student"
        )

        self.instructor = User.objects.create_user(
            username="instructor1",
            password="test12345",
            role="instructor"
        )

    def test_unauthenticated_user_cannot_access_studyspace(self):

        response = self.client.get(
            reverse('folder_list_create')
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_instructor_cannot_access_studyspace(self):

        self.client.force_authenticate(user=self.instructor)

        response = self.client.get(
            reverse('folder_list_create')
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_student_cannot_delete_another_students_document(self):

        pdf = SimpleUploadedFile(
            "notes.pdf",
            b"Dummy PDF content",
            content_type="application/pdf"
        )

        document = Document.objects.create(
            user=self.student2,
            title="Private Notes",
            file=pdf
        )

        self.client.force_authenticate(user=self.student1)

        response = self.client.delete(
            reverse('document_delete', args=[document.id])
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.assertTrue(
          Document.objects.filter(id=document.id).exists()
        )
