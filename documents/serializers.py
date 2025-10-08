from rest_framework import serializers
from .models import Document


class DocumentUploadSerializer(serializers.Serializer):
    file = serializers.FileField()


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['id', 'file_name', 'file_size', 'content_type', 'chunk_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']