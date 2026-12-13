from django.urls import path
from .views import (
    folder_list_create,
    folder_delete,
    document_list_create,
    document_delete,
    document_download,
)

urlpatterns = [
    path('folders/', folder_list_create, name='folder_list_create'),
    path('folders/<int:pk>/', folder_delete, name='folder_delete'),
    path('documents/', document_list_create, name='document_list_create'),
    path('documents/<int:pk>/', document_delete, name='document_delete'),
    path('documents/<int:pk>/download/',document_download,name='document_download')
]
