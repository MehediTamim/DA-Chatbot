from django.urls import path
from .views import ChatAPIView, MessageHistoryAPIView

urlpatterns = [
    path('', ChatAPIView.as_view(), name='chat'),
    path('session/<uuid:session_id>/messages/', MessageHistoryAPIView.as_view(), name='message-history'),
]
