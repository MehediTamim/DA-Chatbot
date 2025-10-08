from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import StreamingHttpResponse
from .models import ChatSession, ChatMessage
from .serializers import ChatRequestSerializer, ChatMessageSerializer, ChatSessionSerializer
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import json
import os

class ChatAPIView(APIView):
    @swagger_auto_schema(
        operation_description="Send a message to the chatbot and receive AI response (placeholder for LangGraph integration)",
        request_body=ChatRequestSerializer,
        responses={
            200: openapi.Response(
                description="Message sent successfully",
                examples={
                    'application/json': {
                        'session_id': 'abc-123-uuid',
                        'message_id': 'msg-456-uuid',
                        'message': 'Streaming endpoint - integrate with LangGraph agent'
                    }
                }
            ),
            400: "Bad Request - Invalid input"
        },
        tags=['Chat']
    )
    def post(self, request):
        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        session_token = serializer.validated_data['session_token']
        user_message = serializer.validated_data['message']
        
        session, created = ChatSession.objects.get_or_create(
            session_token=session_token,
            defaults={
                'ip_address': self.get_client_ip(request),
                'user_agent': request.META.get('HTTP_USER_AGENT', '')
            }
        )
        
        user_msg = ChatMessage.objects.create(
            session=session,
            role='user',
            content=user_message
        )
        
        return Response({
            'session_id': str(session.id),
            'message_id': str(user_msg.id),
            'message': 'Streaming endpoint - integrate with LangGraph agent'
        })
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

class MessageHistoryAPIView(APIView):
    @swagger_auto_schema(
        operation_description="Retrieve conversation history for a specific chat session",
        manual_parameters=[
            openapi.Parameter('session_id', openapi.IN_PATH, description="UUID of the chat session", type=openapi.TYPE_STRING),
            openapi.Parameter('limit', openapi.IN_QUERY, description="Number of messages to retrieve (default: 50)", type=openapi.TYPE_INTEGER),
            openapi.Parameter('offset', openapi.IN_QUERY, description="Pagination offset (default: 0)", type=openapi.TYPE_INTEGER),
        ],
        responses={
            200: openapi.Response(
                description="Chat history retrieved successfully",
                examples={
                    'application/json': {
                        'success': True,
                        'session_id': 'abc-123-uuid',
                        'title': 'Django Questions',
                        'total_messages': 24,
                        'messages': [
                            {
                                'id': 'msg-1-uuid',
                                'role': 'user',
                                'content': 'What is Django?',
                                'created_at': '2025-10-08T10:30:00Z'
                            },
                            {
                                'id': 'msg-2-uuid',
                                'role': 'assistant',
                                'content': 'Django is a Python web framework...',
                                'created_at': '2025-10-08T10:30:02Z'
                            }
                        ]
                    }
                }
            ),
            404: "Session not found"
        },
        tags=['Chat']
    )
    def get(self, request, session_id):
        try:
            session = ChatSession.objects.get(id=session_id, is_active=True)
        except ChatSession.DoesNotExist:
            return Response(
                {'error': 'Session not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        limit = int(request.query_params.get('limit', 50))
        offset = int(request.query_params.get('offset', 0))
        
        messages = session.messages.filter(is_active=True).order_by('created_at')[offset:offset+limit]
        
        return Response({
            'success': True,
            'session_id': str(session.id),
            'title': session.title,
            'total_messages': session.messages.filter(is_active=True).count(),
            'messages': ChatMessageSerializer(messages, many=True).data
        })