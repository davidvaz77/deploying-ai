"""
Test the Wikipedia service
"""

import sys
from pathlib import Path

# Add parent directory to path so we can import from services
sys.path.append(str(Path(__file__).parent))

from services.wikipedia_service import handle_wikipedia_query

# Test queries - using Wikipedia article titles
test_queries = [
    "Gradient descent",  # Proper Wikipedia title
    "Artificial neural network",  # Proper Wikipedia title
]

print("🧪 Testing Wikipedia Service")
print("=" * 60)

for query in test_queries:
    print(f"\n📝 User Query: {query}")
    print("-" * 60)
    
    response = handle_wikipedia_query(query)
    print(f"🤖 Socrates: {response}")
    print()