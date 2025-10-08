from rest_framework import serializers
from .models import Document, DocumentChunk

class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['id', 'file_name', 'file_size', 'chunk_count', 'created_at']
        read_only_fields = ['id', 'created_at', 'chunk_count']

class DocumentUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    
    def validate_file(self, value):
        if not value.name.endswith('.txt'):
            raise serializers.ValidationError("Only .txt files are allowed")
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("File size must not exceed 5MB")
        return value


