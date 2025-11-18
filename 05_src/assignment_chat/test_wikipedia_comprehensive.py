"""
Comprehensive test for Wikipedia service
Tests both natural questions and direct topics
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from services.wikipedia_service import handle_wikipedia_query

print("🧪 Testing Wikipedia Service (Comprehensive)")
print("=" * 60)

# Test 1: Natural language questions
print("\n📚 TEST 1: Natural Language Questions")
print("=" * 60)

natural_questions = [
    "What is gradient descent?",
    "Explain neural networks to me",
]

for query in natural_questions:
    print(f"\n📝 User Query: {query}")
    print("-" * 60)
    response = handle_wikipedia_query(query)
    print(f"🤖 Socrates: {response}")

# Test 2: Direct topic names
print("\n\n📚 TEST 2: Direct Topic Names")
print("=" * 60)

direct_topics = [
    "Machine learning",
    "Deep learning",
]

for query in direct_topics:
    print(f"\n📝 User Query: {query}")
    print("-" * 60)
    response = handle_wikipedia_query(query)
    print(f"🤖 Socrates: {response}")