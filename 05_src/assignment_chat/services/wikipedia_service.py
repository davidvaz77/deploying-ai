"""
Wikipedia Service
Fetches information from Wikipedia API and transforms it into educational responses
"""

import requests
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from parent directory (05_src/)
parent_dir = Path(__file__).parent.parent.parent  # Go up to 05_src/
env_path = parent_dir / ".env"
secrets_path = parent_dir / ".secrets"

load_dotenv(env_path)
load_dotenv(secrets_path)

client = OpenAI()


def extract_search_term(user_query):
    """
    Extract the main search term from a user's question.
    
    Example:
        "What is gradient descent?" -> "gradient descent"
        "Explain neural networks to me" -> "neural networks"
    
    Args:
        user_query: User's natural language question
    
    Returns:
        Cleaned search term suitable for Wikipedia
    """
    
    # Simple keyword extraction using OpenAI
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Extract the main topic/concept from the user's question. Return ONLY the topic name, nothing else. Examples: 'What is gradient descent?' -> 'gradient descent', 'Explain neural networks' -> 'neural network'"
            },
            {
                "role": "user",
                "content": user_query
            }
        ],
        temperature=0,
        max_tokens=20
    )
    
    return response.choices[0].message.content.strip()


def search_wikipedia(query, limit=1):
    """
    Search Wikipedia for a topic and return article summaries.
    
    Args:
        query: Search term
        limit: Number of results to return (default 1)
    
    Returns:
        Dictionary with 'title', 'extract', and 'url' keys, or None if not found
    """
    
    # MediaWiki API endpoint (more reliable than REST API)
    url = "https://en.wikipedia.org/w/api.php"
    
    # Clean the query
    clean_query = query.strip()
    
    # Parameters for the API request
    params = {
        "action": "query",
        "format": "json",
        "titles": clean_query,
        "prop": "extracts|info",
        "exintro": True,  # Only get introduction
        "explaintext": True,  # Plain text, no HTML
        "inprop": "url"  # Include URL
    }
    
    # User-Agent header (Wikipedia requires this)
    headers = {
        "User-Agent": "SocratesAI/1.0 (Educational chatbot; contact: student@example.com)"
    }
    
    try:
        # Make API request with headers
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Extract page data
            pages = data.get('query', {}).get('pages', {})
            
            # Get the first (and usually only) page
            for page_id, page_data in pages.items():
                # Check if page exists (page_id != -1)
                if page_id != '-1' and 'extract' in page_data:
                    return {
                        'title': page_data.get('title', ''),
                        'extract': page_data.get('extract', ''),
                        'url': page_data.get('fullurl', f"https://en.wikipedia.org/wiki/{clean_query.replace(' ', '_')}")
                    }
            
            # If we get here, page wasn't found
            print(f"Wikipedia: Page not found for '{clean_query}'")
            return None
            
        else:
            print(f"Wikipedia API error: Status {response.status_code}")
            return None
            
    except requests.exceptions.Timeout:
        print("Wikipedia API timeout")
        return None
    except Exception as e:
        print(f"Error fetching from Wikipedia: {e}")
        return None


def transform_wikipedia_response(wiki_data, user_query):
    """
    Transform raw Wikipedia content into an educational, Socratic response.
    
    Args:
        wiki_data: Dictionary with Wikipedia article data
        user_query: Original user question
    
    Returns:
        Transformed educational response as string
    """
    
    if not wiki_data:
        return "I couldn't find information on Wikipedia for that topic. Could you rephrase your question or ask about something else?"
    
    # Create prompt for transformation
    system_prompt = """You are Socrates, a witty and intelligent AI learning assistant.
    
Your task: Transform Wikipedia content into an engaging, educational response.

Style:
- Conversational and warm
- Break down complex ideas
- Use analogies when helpful
- Ask follow-up questions to encourage deeper thinking
- Be enthusiastic about learning

Important: Don't just regurgitate the Wikipedia text. TEACH the concept."""

    user_prompt = f"""The student asked: "{user_query}"

Wikipedia provides this information:

Title: {wiki_data['title']}
Content: {wiki_data['extract']}
Source: {wiki_data['url']}

Transform this into an engaging educational response that:
1. Answers their question clearly
2. Explains the concept in an accessible way
3. Maybe asks a follow-up question to deepen understanding
4. Mentions this came from Wikipedia (cite the source naturally)

Keep it concise (2-3 paragraphs max)."""

    # Call OpenAI to transform the response
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7,
        max_tokens=400
    )
    
    return response.choices[0].message.content


def handle_wikipedia_query(user_query):
    """
    Main function to handle a Wikipedia-based query.
    
    Args:
        user_query: User's question (can be natural language)
    
    Returns:
        Educational response based on Wikipedia content
    """
    
    # Step 1: Extract the main search term from the question
    search_term = extract_search_term(user_query)
    print(f"Extracted search term: '{search_term}'")
    
    # Step 2: Search Wikipedia
    wiki_data = search_wikipedia(search_term)
    
    # Step 3: Transform the response
    transformed_response = transform_wikipedia_response(wiki_data, user_query)
    
    return transformed_response


# Test function
if __name__ == "__main__":
    # Test the Wikipedia service
    test_queries = [
        "gradient descent",
        "neural networks",
        "machine learning"
    ]
    
    print("Testing Wikipedia Service...")
    print("=" * 60)
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        print("-" * 60)
        response = handle_wikipedia_query(query)
        print(response)
        print()