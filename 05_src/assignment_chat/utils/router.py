"""
Router Module
Decides which service (Wikipedia, RAG, or Web Search) should handle a user query
"""

from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path
from typing import Literal

# Load environment variables
parent_dir = Path(__file__).parent.parent.parent  # Go up to 05_src/
env_path = parent_dir / ".env"
secrets_path = parent_dir / ".secrets"

load_dotenv(env_path)
load_dotenv(secrets_path)

client = OpenAI()

ServiceType = Literal["wikipedia", "rag", "web_search", "general"]


def route_query(user_query: str) -> ServiceType:
    """
    Determine which service should handle the user's query.
    
    Args:
        user_query: User's question
    
    Returns:
        Service type: "wikipedia", "rag", "web_search", or "general"
    """
    
    routing_prompt = f"""You are a query router for an AI learning assistant. Analyze the user's query and determine which service should handle it.

Services available:
1. **wikipedia**: For general concept definitions, explanations of AI/ML/data science terms
   - Examples: "What is gradient descent?", "Explain neural networks", "Define overfitting"
   
2. **rag**: For questions about course curriculum, modules, lessons, what was taught/learned
   - Examples: "What did we learn in Module 3?", "What does the course say about prompts?", "Explain the lesson on AI ethics"
   
3. **web_search**: For current events, recent developments, latest trends, news about AI/tech
   - Examples: "Latest AI breakthroughs?", "Recent trends in LLMs?", "What's new with OpenAI?"
   
4. **general**: For greetings, casual conversation, unclear queries
   - Examples: "Hello", "How are you?", "Thanks", "What can you do?"

User query: "{user_query}"

Respond with ONLY ONE WORD: wikipedia, rag, web_search, or general

Your response:"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a query routing classifier. Respond with only one word."},
                {"role": "user", "content": routing_prompt}
            ],
            temperature=0,  # Deterministic routing
            max_tokens=10
        )
        
        route = response.choices[0].message.content.strip().lower()
        
        # Validate route
        if route in ["wikipedia", "rag", "web_search", "general"]:
            return route
        else:
            # Default to general if unclear
            return "general"
    
    except Exception as e:
        print(f"Routing error: {e}")
        return "general"


def explain_routing(user_query: str, route: ServiceType) -> str:
    """
    Explain why a query was routed to a specific service (for debugging/transparency)
    
    Args:
        user_query: User's question
        route: Service that was chosen
    
    Returns:
        Explanation string
    """
    
    explanations = {
        "wikipedia": "📖 Routing to Wikipedia - This query is asking for a general concept definition.",
        "rag": "📚 Routing to Course Materials (RAG) - This query is about course curriculum.",
        "web_search": "🌐 Routing to Web Search - This query is about current/recent developments.",
        "general": "💬 Handling as general conversation - Casual chat or greeting."
    }
    
    return explanations.get(route, "Routing to default service.")


# Test function
if __name__ == "__main__":
    print("🧪 Testing Query Router")
    print("=" * 60)
    
    test_queries = [
        "What is gradient descent?",
        "What did we learn in Module 3?",
        "What are the latest AI trends?",
        "Hello, how are you?",
        "Explain neural networks",
        "What does the course say about prompt engineering?",
        "Recent developments in large language models?",
    ]
    
    for query in test_queries:
        route = route_query(query)
        explanation = explain_routing(query, route)
        
        print(f"\n📝 Query: {query}")
        print(f"   {explanation}")
        print(f"   🎯 Route: {route}")