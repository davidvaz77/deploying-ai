"""
Test the Router
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from utils.router import route_query, explain_routing

print("🧪 Testing Query Router")
print("=" * 60)

test_queries = [
    # Wikipedia queries
    "What is gradient descent?",
    "Explain neural networks",
    "Define overfitting",
    
    # RAG queries
    "What did we learn in Module 3?",
    "What does the course say about prompt engineering?",
    "Explain the lesson on AI ethics",
    
    # Web search queries
    "What are the latest AI trends?",
    "Recent developments in large language models?",
    "What's new with OpenAI?",
    
    # General queries
    "Hello, how are you?",
    "Thanks for your help!",
    "What can you do?",
]

print("\n🎯 Testing Query Classification")
print("=" * 60)

for query in test_queries:
    route = route_query(query)
    explanation = explain_routing(query, route)
    
    print(f"\n📝 Query: {query}")
    print(f"   {explanation}")
    
    # Visual indicator
    if route == "wikipedia":
        icon = "📖"
    elif route == "rag":
        icon = "📚"
    elif route == "web_search":
        icon = "🌐"
    else:
        icon = "💬"
    
    print(f"   {icon} Routed to: {route.upper()}")