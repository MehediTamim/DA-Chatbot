from langchain_experimental.text_splitter import SemanticChunker
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from django.conf import settings
from .models import Document, DocumentChunk
import os


class DocumentService:
    def __init__(self):
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=os.getenv('GEMINI_API_KEY')
        )
        self.text_splitter = SemanticChunker(
            self.embeddings,
            breakpoint_threshold_type="percentile"
        )
    
    def chunk_text(self, text):
        docs = self.text_splitter.create_documents([text])
        return [doc.page_content for doc in docs]
    
    def generate_embedding(self, text):
        return self.embeddings.embed_query(text)
    
    def process_document(self, document):
        chunks = self.chunk_text(document.original_content)
        document.chunk_count = len(chunks)
        document.save()
        
        for index, chunk_text in enumerate(chunks):
            embedding = self.generate_embedding(chunk_text)
            DocumentChunk.objects.create(
                document=document,
                chunk_text=chunk_text,
                chunk_index=index,
                embedding=embedding
            )
        
        return document
    
    def search_similar_chunks(self, query, limit=5):
        from pgvector.django import CosineDistance
        query_embedding = self.generate_embedding(query)
        
        chunks = DocumentChunk.objects.filter(is_active=True).order_by(
            CosineDistance('embedding', query_embedding)
        )[:limit]
        
        return chunks