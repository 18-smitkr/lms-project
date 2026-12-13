from rest_framework import serializers
from .models import Folder, Document

# Serializer for the Folder model
# converts Folder instances to JSON format and vice versa
# read_only_fields: Prevents clients from modifying automatically generated fields.

class FolderSerializer(serializers.ModelSerializer):

    class Meta:
        model = Folder
        fields = ['id', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']

# Serializer for the Document model
# converts Document instances to JSON format and vice versa
# class Meta specifies the model and fields to be serialized
class DocumentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Document
        fields = [
            'id',
            'title',
            'file',
            'folder',
            'uploaded_at',
        ]
        read_only_fields = ['id', 'uploaded_at']