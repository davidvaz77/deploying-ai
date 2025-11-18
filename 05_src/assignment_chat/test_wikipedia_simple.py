"""
Simple test for Wikipedia API
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from services.wikipedia_service import search_wikipedia

# Test queries with exact Wikipedia titles
test_queries = [
    "Gradient descent",  # Exact Wikipedia title
    "Artificial neural network",  # Exact Wikipedia title
    "Machine learning",  # Exact Wikipedia title
]

print("🧪 Testing Wikipedia API")
print("=" * 60)

for query in test_queries:
    print(f"\n📝 Query: {query}")
    print("-" * 60)
    
    result = search_wikipedia(query)
    
    if result:
        print(f"✅ Found!")
        print(f"   Title: {result['title']}")
        print(f"   URL: {result['url']}")
        print(f"   Extract (first 200 chars): {result['extract'][:200]}...")
    else:
        print(f"❌ Not found")