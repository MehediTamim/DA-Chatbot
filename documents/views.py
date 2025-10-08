from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from .models import Document
from .serializers import DocumentUploadSerializer, DocumentSerializer
from .services import DocumentService
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import time

class DocumentUploadAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    
    @swagger_auto_schema(
        operation_description="Upload a .txt file to the knowledge base. The file will be semantically chunked and embedded using Google Gemini for vector search.",
        consumes=['multipart/form-data'],
        manual_parameters=[
            openapi.Parameter(
                'file',
                in_=openapi.IN_FORM,
                type=openapi.TYPE_FILE,
                required=True,
                description='Text file to upload (.txt only, max 5MB)'
            )
        ],
        responses={
            201: openapi.Response(
                description="Document uploaded and processed successfully",
                examples={
                    'application/json': {
                        'success': True,
                        'document_id': 'doc-123-uuid',
                        'file_name': 'django_docs.txt',
                        'file_size': 52480,
                        'chunk_count': 45,
                        'processing_time_ms': 3200
                    }
                }
            ),
            400: "Bad Request - Invalid file format or size"
        },
        tags=['Documents']
    )
    def post(self, request):
        serializer = DocumentUploadSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        uploaded_file = serializer.validated_data['file']
        
        try:
            content = uploaded_file.read().decode('utf-8')
        except UnicodeDecodeError:
            return Response(
                {'error': 'File must be valid UTF-8 encoded text'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        document = Document.objects.create(
            file_name=uploaded_file.name,
            file_size=uploaded_file.size,
            original_content=content
        )
        
        start_time = time.time()
        
        service = DocumentService()
        service.process_document(document)
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return Response({
            'success': True,
            'document_id': str(document.id),
            'file_name': document.file_name,
            'file_size': document.file_size,
            'chunk_count': document.chunk_count,
            'processing_time_ms': processing_time
        }, status=status.HTTP_201_CREATED)