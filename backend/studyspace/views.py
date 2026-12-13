from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.http import FileResponse

from .models import Folder , Document
from .serializers import FolderSerializer , DocumentSerializer

# View to handle listing and creating folders in the study space
# @api_view(['GET', 'POST']) decorator specifies that this view can handle GET and POST requests.
# @permission_classes([IsAuthenticated]) decorator ensures that only authenticated users can access this view.
# serializer.save(user=request.user) saves the folder instance with the currently authenticated user as the owner.


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def folder_list_create(request):

    if request.user.role != 'student':
        return Response(
            {"error": "Only students can manage study folders."},
            status=status.HTTP_403_FORBIDDEN
        )

    if request.method == 'GET':

        folders = Folder.objects.filter(user=request.user)

        serializer = FolderSerializer(
            folders,
            many=True
        )

        return Response(serializer.data)

    serializer = FolderSerializer(data=request.data)

    if serializer.is_valid():

        serializer.save(user=request.user)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# View to handle deleting a specific folder in the study space
# folder = Folder.objects.get(id=pk, user=request.user):- This line attempts to retrieve a Folder object with the specified primary key (pk) that belongs to the currently authenticated user. If no such folder exists, a Folder.DoesNotExist exception is raised, which is caught in the except block to return a 404 Not Found response.
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def folder_delete(request, pk):

    if request.user.role != 'student':
        return Response(
            {"error": "Only students can manage study folders."},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        folder = Folder.objects.get(
            id=pk,
            user=request.user
        )
    except Folder.DoesNotExist:
        return Response(
            {"error": "Folder not found."},
            status=status.HTTP_404_NOT_FOUND
        )

    folder.delete()

    return Response(
        status=status.HTTP_204_NO_CONTENT
    )

# View to handle listing and creating documents in the study space
# @api_view(['GET', 'POST']) decorator specifies that this view can handle GET and POST requests.
# @permission_classes([IsAuthenticated]) decorator ensures that only authenticated users can access this view.
# folder = serializer.validated_data.get('folder'):- This line retrieves the folder instance from the validated data of the serializer. It checks whether the selected folder belongs to the currently authenticated user. If the folder does not belong to the user, a 403 Forbidden response is returned, preventing unauthorized access to another student's folder.
# Document.objects.filter(user=request.user):- This line retrieves all Document instances that belong to the currently authenticated user. It filters the documents based on the user field, ensuring that only documents associated with the logged-in student are returned in the GET request.

# if folder and folder.user != request.user:= This condition checks if a folder is provided in the request and whether the folder's owner is different from the currently authenticated user. If both conditions are true, it means the user is trying to upload a document to another student's folder, which is not allowed. In this case, a 403 Forbidden response is returned with an appropriate error message.
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def document_list_create(request):

    if request.user.role != 'student':
        return Response(
            {"error": "Only students can manage study documents."},
            status=status.HTTP_403_FORBIDDEN
        )

    # GET: List documents belonging to the logged-in student
    if request.method == 'GET':

        documents = Document.objects.filter(user=request.user)

        serializer = DocumentSerializer(
            documents,
            many=True
        )

        return Response(serializer.data)

    # POST: Upload a new document
    serializer = DocumentSerializer(data=request.data)

    if serializer.is_valid():

        folder = serializer.validated_data.get('folder')

        # Check whether the selected folder belongs to this student
        if folder and folder.user != request.user:
            return Response(
                {"error": "You cannot upload documents to another student's folder."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer.save(user=request.user)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )




# Document.objects.get(id=pk, user=request.user):- This line attempts to retrieve a Document object with the specified primary key (pk) that belongs to the currently authenticated user. If no such document exists, a Document.DoesNotExist exception is raised, which is caught in the except block to return a 404 Not Found response.
# Delete the actual file from storage using document.file.delete(save=False):- This line deletes the physical file associated with the Document instance from the storage backend (e.g., local filesystem, cloud storage). The save=False argument prevents Django from saving the model instance after deleting the file, as we are going to delete the database record next.
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def document_delete(request, pk):

    if request.user.role != 'student':
        return Response(
            {"error": "Only students can manage study documents."},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        document = Document.objects.get(
            id=pk,
            user=request.user
        )

    except Document.DoesNotExist:
        return Response(
            {"error": "Document not found."},
            status=status.HTTP_404_NOT_FOUND
        )

    # Delete the actual file from storage
    document.file.delete(save=False)

    # Delete the database record
    document.delete()

    return Response(
        status=status.HTTP_204_NO_CONTENT
    )


#

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def document_download(request, pk):

    if request.user.role != 'student':
        return Response(
            {"error": "Only students can access study documents."},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        document = Document.objects.get(
            id=pk,
            user=request.user
        )
    except Document.DoesNotExist:
        return Response(
            {"error": "Document not found."},
            status=status.HTTP_404_NOT_FOUND
        )

    return FileResponse(
        document.file.open('rb'),
        as_attachment=True,
        filename=document.file.name.split('/')[-1]
    )
