import os
from langchain_google_genai import ChatGoogleGenerativeAI


def generate_title(user_query: str) -> str:
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-lite",
        google_api_key=os.getenv('GEMINI_API_KEY'),
        temperature=0.3
    )
    
    prompt = f"""Create a title for the chat thread (max 5 words) for: "{user_query}".
                so based on the user query, generate a relevant title for the chat thread like chatgpt, google ai studio and so on.
                just return the title, no other text.
                <title>
                """
    
    try:
        response = llm.invoke(prompt)
        title = response.content.strip().replace('"', '')
        return title[:50] + "..." if len(title) > 50 else title
    except Exception:
        return user_query[:40] + "..." if len(user_query) > 40 else user_query