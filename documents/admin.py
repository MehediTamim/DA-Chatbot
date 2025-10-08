from django.contrib import admin
from .models import Document, DocumentChunk

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['file_name', 'file_size', 'chunk_count', 'created_at', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['file_name']
    readonly_fields = ['id', 'created_at', 'updated_at', 'chunk_count']

@admin.register(DocumentChunk)
class DocumentChunkAdmin(admin.ModelAdmin):
    list_display = ['document', 'chunk_index', 'text_preview', 'created_at', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['chunk_text', 'document__file_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    def text_preview(self, obj):
        return obj.chunk_text[:50] + '...' if len(obj.chunk_text) > 50 else obj.chunk_text
    text_preview.short_description = 'Text'