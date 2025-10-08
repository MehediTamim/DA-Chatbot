# DaChatbot - Document-Aware AI Chatbot

Production-ready Django chatbot with RAG capabilities using LangGraph agent, PostgreSQL with pgvector, and Google Gemini for real-time streaming responses.

## Features

- **Anonymous Session Management**: No login required, UUID-based sessions
- **Smart Title Generation**: AI-powered session titles from user messages
- **LangGraph Agent**: Intelligent RAG with chat history and document search
- **Real-time Streaming**: Token-by-token SSE responses
- **Document Processing**: .txt file upload with semantic chunking
- **Vector Search**: Semantic similarity using Gemini embeddings
- **Professional API**: Standardized responses with comprehensive error handling

## Tech Stack

- **Backend**: Django 5.1.3 + Django REST Framework
- **Database**: PostgreSQL 16+ with pgvector extension
- **AI/ML**: Google Gemini 2.5 Flash + LangChain + LangGraph
- **Streaming**: Server-Sent Events (SSE)
- **Documentation**: Swagger/OpenAPI

## Quick Start

### Prerequisites
- Python 3.12+
- PostgreSQL 16+ with pgvector
- Google Gemini API key

### Installation

1. **Setup Environment**
   ```bash
   git clone <repository>
   cd DaChatbot
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Database Setup**
   ```bash
   sudo -u postgres psql
   CREATE DATABASE chatbot_db;
   \c chatbot_db
   CREATE EXTENSION vector;
   \q
   ```

3. **Environment Configuration**
   Create `.env` file:
   ```
   SECRET_KEY=your-secret-key
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   DB_NAME=chatbot_db
   DB_USER=postgres
   DB_PASSWORD=your-password
   DB_HOST=localhost
   DB_PORT=5432
   GEMINI_API_KEY=your-gemini-api-key
   ```

4. **Run Application**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

Server available at `http://localhost:8000`

## API Documentation

- **Swagger UI**: `http://localhost:8000/swagger/`
- **ReDoc**: `http://localhost:8000/redoc/`
- **OpenAPI**: `http://localhost:8000/swagger.json`

## API Endpoints

### 1. Chat API (Streaming)
**POST** `/api/chat/`

**Request:**
```json
{
  "session_token": "optional-uuid",
  "message": "Your question"
}
```

**Response:** Server-Sent Events stream
```
data: {"session_token": "uuid", "session_id": "uuid"}
data: {"content": "Hello"}
data: {"content": " there"}
data: {"done": true, "session_token": "uuid"}
```

**Screenshots:**

*Chat streaming without session token:*
![Chat Streaming Without Session Token](images/ChatStreaminResponseWithoutSessionToken.png)

*Chat streaming with session token:*
![Chat Streaming With Session Token](images/ChatStreaminResponseWithSessionToken.png)

### 2. Message History
**GET** `/api/chat/session/{session_id}/messages/`

**Query Parameters:**
- `limit` (default: 50)
- `offset` (default: 0)

**Response:**
```json
{
  "success": true,
  "data": {
    "session_id": "uuid",
    "title": "Session Title",
    "total_messages": 24,
    "messages": [...]
  }
}
```

**Screenshot:**

*Session messages view:*
![Session Messages](images/SessionMessages.png)

### 3. Document Upload
**POST** `/api/document/`

**Request:** `multipart/form-data` with `.txt` file

**Response:**
```json
{
  "success": true,
  "data": {
    "document_id": "uuid",
    "file_name": "document.txt",
    "file_size": 52480,
    "chunk_count": 45,
    "processing_time_ms": 3200
  }
}
```

**Screenshot:**

*Document upload interface:*
![Document Upload](images/DocumentUpload.png)

## System Architecture

```
Frontend (Browser) → Django API → LangGraph Agent → Document Service → PostgreSQL
     │                    │              │                │              │
     │                    │              │                │              │
Session Token         APIResponse    StateGraph      Semantic      Vector Storage
SSE Client           Error Handling   Tools          Chunking      pgvector
File Upload          Swagger Docs     Gemini LLM     Embeddings    Audit Trails
```

## Project Structure

```
DaChatbot/
├── config/              # Django settings & URLs
├── core/                # BaseModel & APIResponse utilities
├── chat/                # Chat functionality
│   ├── models.py       # ChatSession, ChatMessage
│   ├── views.py        # Streaming API endpoints
│   ├── agent_service.py # LangGraph RAG agent
│   └── generate_title.py # AI title generation
├── documents/           # Document management
│   ├── models.py       # Document, DocumentChunk
│   ├── views.py        # Upload endpoint
│   ├── services.py     # Processing & vector search
│   └── admin.py        # Admin interface
├── api_documentation/  # System documentation
└── requirements.txt
```

## Database Schema

- **ChatSession**: session_token, title, ip_address, user_agent
- **ChatMessage**: session (FK), role, content, timestamps
- **Document**: file_name, file_size, original_content, chunk_count
- **DocumentChunk**: document (FK), chunk_text, chunk_index, embedding (768D)

## Key Features

### Anonymous Session Management
- UUID v4 session tokens
- Auto-generated AI titles
- Browser localStorage persistence
- No authentication required

### LangGraph Agent
- StateGraph with MessagesState
- Chat history retrieval tool
- Document search tool
- Intelligent tool selection

### Real-time Streaming
- Server-Sent Events (SSE)
- Token-by-token response delivery
- Proper async/sync bridging
- Error handling in streams

### Document Processing
- Semantic chunking with LangChain
- Gemini embeddings (768D)
- Vector similarity search
- pgvector integration

## Development

### Testing
```bash
python test_streaming.py  # Test streaming API
python manage.py test     # Run Django tests
```

### Admin Panel
Access at `http://localhost:8000/admin/`

### Monitoring
- Django logs for debugging
- Database query optimization
- Vector search performance
- API response times

## Production Considerations

### Performance
- Vector indexing for fast similarity search
- Chunk limits optimized for response time
- Streaming for real-time user experience
- Database connection pooling ready

### Security
- Input validation and sanitization
- File type and size restrictions
- Error message sanitization
- Environment variable protection

### Scalability
- Microservices architecture ready
- Celery + Redis integration planned
- Multi-format file support planned
- Multi-modal chat capabilities planned

## Future Enhancements

Based on previous project experience (QueryInside, Vizmatics, Retina, Government Procurement):

- **Advanced Data Pipeline**: Celery + Redis background processing
- **Multi-modal Chat**: Image upload and analysis during conversations
- **Document Intelligence**: Smart parsing, entity extraction, classification
- **Enterprise Features**: User authentication, analytics, multi-language support

## License

MIT