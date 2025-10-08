import os
import re
from langchain_google_genai import ChatGoogleGenerativeAI


def generate_title(user_query: str) -> str:
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-lite",
        google_api_key=os.getenv('GEMINI_API_KEY'),
        temperature=0.3
    )
    
    prompt = f"""Create a concise and relevant title for a chat conversation based on the user's first message.

                User Query: "{user_query}"

                Requirements:
                - Title should be 3-6 words maximum
                - Should capture the main topic or intent
                - Should be similar to how ChatGPT or Google AI Studio generates titles
                - Must be clear and descriptive

                Return your response in this exact format:
                <title>Your generated title here</title>

                Return ONLY the title wrapped in tags, no other text."""
    
    try:
        response = llm.invoke(prompt)
        content = response.content.strip()
        match = re.search(r'<title>(.*?)</title>', content, re.DOTALL)
        if match:
            title = match.group(1).strip()
            if title:
                return title
        raise ValueError("Could not extract title from response")
        
    except Exception:
        return user_query[:40] + "..." if len(user_query) > 40 else user_query