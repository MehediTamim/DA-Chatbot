import os
from langchain_google_genai import ChatGoogleGenerativeAI


def generate_title(user_query: str) -> str:
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-lite",
        google_api_key=os.getenv('GEMINI_API_KEY'),
        temperature=0.3
    )
    
    prompt = f"""Create a short title (max 6 words) for: "{user_query}"
                Title:
            """
    
    try:
        response = llm.invoke(prompt)
        title = response.content.strip().replace('"', '')
        return title[:50] + "..." if len(title) > 50 else title
    except Exception:
        return user_query[:40] + "..." if len(user_query) > 40 else user_query
