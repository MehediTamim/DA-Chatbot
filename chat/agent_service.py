import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode
from documents.services import DocumentService
from chat.models import ChatMessage, ChatSession


class AgentService:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=os.getenv('GEMINI_API_KEY'),
            temperature=0.0,
            streaming=True
        )
        self.document_service = DocumentService()
    
    def _get_chat_history_tool(self, session_id: str):
        @tool
        def get_chat_history() -> str:
            try:
                session = ChatSession.objects.get(id=session_id)
                messages = list(session.messages.filter(is_active=True).order_by('-created_at')[:10])
                messages.reverse()
                
                if not messages:
                    return "No previous conversation history found."
                
                history = "Previous conversation:\n"
                for msg in messages:
                    role = "User" if msg.role == "user" else "Assistant"
                    history += f"{role}: {msg.content}\n"
                
                return history
            except ChatSession.DoesNotExist:
                return "No conversation history found."
            except Exception as e:
                return f"Error retrieving chat history: {str(e)}"
        
        return get_chat_history
    
    def _get_document_search_tool(self):
        @tool
        def search_documents(query: str) -> str:
            try:
                chunks = self.document_service.search_similar_chunks(query, limit=10)
                
                if not chunks:
                    return "No relevant documents found in the knowledge base."
                
                results = f"Found {len(chunks)} relevant document chunks:\n\n"
                for idx, chunk in enumerate(chunks, 1):
                    results += f"[Chunk {idx}] {chunk.chunk_text}\n\n"
                
                return results
            except Exception as e:
                return f"Error searching documents: {str(e)}"
        
        return search_documents
    
    def _create_graph_for_session(self, session_id: str):
        tools = [
            self._get_chat_history_tool(session_id),
            self._get_document_search_tool()
        ]
        llm_with_tools = self.llm.bind_tools(tools)
        
        def call_agent(state: MessagesState):
            return {"messages": [llm_with_tools.invoke(state["messages"])]}
        
        def should_continue(state: MessagesState):
            last_message = state["messages"][-1]
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                return "tools"
            return END
        
        workflow = StateGraph(MessagesState)
        workflow.add_node("agent", call_agent)
        workflow.add_node("tools", ToolNode(tools))
        workflow.add_edge(START, "agent")
        workflow.add_conditional_edges("agent", should_continue, ["tools", END])
        workflow.add_edge("tools", "agent")
        
        return workflow.compile()
    
    async def stream_response(self, user_message: str, session_id: str):
        try:
            graph = self._create_graph_for_session(session_id)
            
            system_message = SystemMessage(content="""You are a helpful AI assistant with access to a knowledge base and conversation history.

                                                        Your workflow:
                                                        1. First, retrieve the conversation history to understand the context
                                                        2. Then, search the knowledge base for relevant information related to the user's query
                                                        3. Finally, provide a comprehensive answer using both the conversation context and relevant documents

                                                        If no relevant documents are found, politely inform the user that you don't have specific information in the knowledge base, but still try to provide a helpful response based on the conversation context.

                                                        Always be helpful, accurate, and concise.""")
            
            input_messages = [system_message, HumanMessage(content=user_message)]
            
            async for event in graph.astream_events({"messages": input_messages}, version="v2"):
                if event["event"] == "on_chat_model_stream":
                    chunk = event["data"]["chunk"]
                    if hasattr(chunk, 'content') and chunk.content:
                        yield chunk.content
                        
        except Exception as e:
            yield f"I apologize, but I encountered an error: {str(e)}. Please try again."
    
    async def get_response(self, user_message: str, session_id: str) -> str:
        return "".join([chunk async for chunk in self.stream_response(user_message, session_id)])