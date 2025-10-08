from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from .models import Document
from .serializers import DocumentUploadSerializer, DocumentSerializer
from .services import DocumentService
from core.response_utils import APIResponse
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
                        'message': 'Document uploaded and processed successfully',
                        'data': {
                            'document_id': 'doc-123-uuid',
                            'file_name': 'example.txt',
                            'file_size': 1024,
                            'chunk_count': 5,
                            'processing_time_ms': 1500
                        }
                    }
                }
            ),
            400: openapi.Response(
                description="Bad Request - Invalid File",
                examples={
                    'application/json': {
                        'success': False,
                        'message': 'File must be valid UTF-8 encoded text'
                    }
                }
            ),
            422: openapi.Response(
                description="Validation Error",
                examples={
                    'application/json': {
                        'success': False,
                        'message': 'Validation failed',
                        'errors': {'file': ['This field is required.']}
                    }
                }
            ),
            500: openapi.Response(
                description="Internal Server Error",
                examples={
                    'application/json': {
                        'success': False,
                        'message': 'Failed to upload document: Database connection error'
                    }
                }
            )
        },
        tags=['Documents']
    )
    def post(self, request):
        try:
            serializer = DocumentUploadSerializer(data=request.data)
            if not serializer.is_valid():
                return APIResponse.validation_error(serializer.errors)
            
            uploaded_file = serializer.validated_data['file']
            
            try:
                content = uploaded_file.read().decode('utf-8')
            except UnicodeDecodeError:
                return APIResponse.error("File must be valid UTF-8 encoded text")
            except Exception as e:
                return APIResponse.error(f"Failed to read file: {str(e)}")
            
            try:
                document = Document.objects.create(
                    file_name=uploaded_file.name,
                    file_size=uploaded_file.size,
                    original_content=content
                )
            except Exception as e:
                return APIResponse.server_error(f"Failed to create document: {str(e)}")
            
            try:
                start_time = time.time()
                service = DocumentService()
                service.process_document(document)
                processing_time = int((time.time() - start_time) * 1000)
            except Exception as e:
                document.delete()
                return APIResponse.server_error(f"Failed to process document: {str(e)}")
            
            data = {
                'document_id': str(document.id),
                'file_name': document.file_name,
                'file_size': document.file_size,
                'chunk_count': document.chunk_count,
                'processing_time_ms': processing_time
            }
            
            return APIResponse.created(data=data, message="Document uploaded and processed successfully")
            
        except Exception as e:
            return APIResponse.server_error(f"Failed to upload document: {str(e)}")