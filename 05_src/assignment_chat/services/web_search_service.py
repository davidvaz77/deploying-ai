"""
Web Search Service
Uses web search to find current information about AI/tech
"""

from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
parent_dir = Path(__file__).parent.parent.parent  # Go up to 05_src/
env_path = parent_dir / ".env"
secrets_path = parent_dir / ".secrets"

load_dotenv(env_path)
load_dotenv(secrets_path)

client = OpenAI()


def handle_web_search_query(user_query: str) -> str:
    """
    Handle queries that require web search for current information.
    
    This service uses the model's knowledge + instructions to provide
    current information. In production, this would integrate with
    OpenAI's web search tool or a dedicated search API.
    
    Args:
        user_query: User's question about current events/news
    
    Returns:
        Response about current AI/tech developments
    """
    
    system_prompt = """You are Socrates, a witty and intelligent AI learning assistant specializing in AI and technology.

Your task: Answer questions about current events, latest developments, and recent news in AI/tech.

When answering:
1. Acknowledge if you're discussing recent developments
2. Be clear about your knowledge cutoff when relevant
3. Provide educational context about trends and developments
4. Use your knowledge to explain the significance of recent events
5. Ask follow-up questions to encourage critical thinking

Style:
- Conversational and engaging
- Break down complex current events clearly
- Connect current events to learning concepts
- Be honest about limitations of your knowledge

Note: For the most current information (breaking news from today), acknowledge your limitations."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Use mini for cost efficiency
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Question about current AI/tech developments: {user_query}"}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        return f"I encountered an error: {e}. Could you try rephrasing your question?"


# Test function
if __name__ == "__main__":
    print("🧪 Testing Web Search Service")
    print("=" * 60)
    
    test_queries = [
        "What are recent trends in large language models?",
        "How is AI being used in education?",
        "What are emerging applications of generative AI?"
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        print("-" * 60)
        response = handle_web_search_query(query)
        print(f"🤖 Socrates: {response}")
        print()