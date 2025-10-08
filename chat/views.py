from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import StreamingHttpResponse
from .models import ChatSession, ChatMessage
from .serializers import ChatRequestSerializer, ChatMessageSerializer, ChatSessionSerializer
from .agent_service import AgentService
from .generate_title import generate_title
from core.response_utils import APIResponse
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import json
import os
import uuid
import asyncio


class ChatAPIView(APIView):
    @swagger_auto_schema(
        operation_description="Send a message to the chatbot and receive streaming AI response via Server-Sent Events (SSE)",
        request_body=ChatRequestSerializer,
        responses={
            200: openapi.Response(
                description="Streaming response with Server-Sent Events",
                examples={
                    'text/event-stream': 'data: {"content": "Hello"}\n\ndata: {"content": " there"}\n\ndata: {"done": true, "session_token": "abc-123"}\n\n'
                }
            ),
            400: openapi.Response(
                description="Bad Request - Validation Error",
                examples={
                    'application/json': {
                        'success': False,
                        'message': 'Validation failed',
                        'errors': {'message': ['This field is required.']}
                    }
                }
            ),
            404: openapi.Response(
                description="Session Not Found",
                examples={
                    'application/json': {
                        'success': False,
                        'message': 'Session not found'
                    }
                }
            ),
            500: openapi.Response(
                description="Internal Server Error",
                examples={
                    'application/json': {
                        'success': False,
                        'message': 'Failed to process chat request: Database connection error'
                    }
                }
            )
        },
        tags=['Chat']
    )
    def post(self, request):
        try:
            serializer = ChatRequestSerializer(data=request.data)
            if not serializer.is_valid():
                return APIResponse.validation_error(serializer.errors)
            
            session_token = serializer.validated_data.get('session_token')
            user_message = serializer.validated_data.get('message')
            
            if not session_token or session_token.strip() == '':
                try:
                    title = generate_title(user_message)
                except Exception as e:
                    title = user_message[:40] + '...' if len(user_message) > 40 else user_message
                
                session_token = str(uuid.uuid4())
                
                session = ChatSession.objects.create(
                    session_token=session_token,
                    title=title,
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')
                )
            else:
                try:
                    session = ChatSession.objects.get(session_token=session_token)
                except ChatSession.DoesNotExist:
                    return APIResponse.not_found("Session not found")
            
            def event_stream():
                try:
                    user_msg = ChatMessage.objects.create(
                        session=session,
                        role='user',
                        content=user_message
                    )
                    
                    yield f"data: {json.dumps({'session_token': session_token, 'session_id': str(session.id)})}\n\n"
                    agent_service = AgentService()
                    assistant_content = ""
                    
                    try:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        
                        async def stream_generator():
                            nonlocal assistant_content
                            async for chunk in agent_service.stream_response(user_message, str(session.id)):
                                assistant_content += chunk
                                yield chunk
                        
                        async def run_stream():
                            async for chunk in stream_generator():
                                yield chunk
                        
                        async_gen = run_stream()
                        
                        while True:
                            try:
                                chunk = loop.run_until_complete(async_gen.__anext__())
                                yield f"data: {json.dumps({'content': chunk})}\n\n"
                            except StopAsyncIteration:
                                break
                        
                        loop.close()
                        
                        if assistant_content:
                            ChatMessage.objects.create(
                                session=session,
                                role='assistant',
                                content=assistant_content
                            )
                        else:
                            assistant_content = "I apologize, but I couldn't generate a response. Please try again."
                            ChatMessage.objects.create(
                                session=session,
                                role='assistant',
                                content=assistant_content
                            )
                        
                        yield f"data: {json.dumps({'done': True, 'session_token': session_token})}\n\n"
                        
                    except Exception as e:
                        error_message = f"An error occurred: {str(e)}"
                        yield f"data: {json.dumps({'error': error_message})}\n\n"
                        
                        ChatMessage.objects.create(
                            session=session,
                            role='assistant',
                            content=error_message
                        )
                
                except Exception as e:
                    error_message = f"Failed to process request: {str(e)}"
                    yield f"data: {json.dumps({'error': error_message})}\n\n"
            
            response = StreamingHttpResponse(
                event_stream(),
                content_type='text/event-stream'
            )
            response['Cache-Control'] = 'no-cache'
            response['X-Accel-Buffering'] = 'no'
            return response
            
        except Exception as e:
            return APIResponse.server_error(f"Failed to process chat request: {str(e)}")
    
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
                        'message': 'Messages retrieved successfully',
                        'data': {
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
                }
            ),
            400: openapi.Response(
                description="Bad Request - Invalid Parameters",
                examples={
                    'application/json': {
                        'success': False,
                        'message': 'Invalid limit or offset parameter'
                    }
                }
            ),
            404: openapi.Response(
                description="Session Not Found",
                examples={
                    'application/json': {
                        'success': False,
                        'message': 'Session not found'
                    }
                }
            ),
            500: openapi.Response(
                description="Internal Server Error",
                examples={
                    'application/json': {
                        'success': False,
                        'message': 'Failed to retrieve messages: Database connection error'
                    }
                }
            )
        },
        tags=['Chat']
    )
    def get(self, request, session_id):
        try:
            session = ChatSession.objects.get(id=session_id, is_active=True)
        except ChatSession.DoesNotExist:
            return APIResponse.not_found("Session not found")
        except Exception as e:
            return APIResponse.server_error(f"Failed to retrieve session: {str(e)}")
        
        try:
            limit = int(request.query_params.get('limit', 50))
            offset = int(request.query_params.get('offset', 0))
            
            queryset = session.messages.filter(is_active=True).order_by('created_at')
            messages = queryset[offset:offset + limit]
            
            data = {
                'session_id': str(session.id),
                'title': session.title,
                'total_messages': session.messages.filter(is_active=True).count(),
                'messages': ChatMessageSerializer(messages, many=True).data
            }
            
            return APIResponse.success(data=data, message="Messages retrieved successfully")
            
        except ValueError as e:
            return APIResponse.error("Invalid limit or offset parameter")
        except Exception as e:
            return APIResponse.server_error(f"Failed to retrieve messages: {str(e)}")