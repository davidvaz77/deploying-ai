"""
Test the Curriculum RAG Service
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from services.rag_service import CurriculumRAG, handle_curriculum_query

print("🧪 Testing Curriculum RAG Service")
print("=" * 60)

# Initialize RAG system
rag = CurriculumRAG()

# Check if documents are loaded
stats = rag.get_collection_stats()
print(f"\n📊 Collection Stats:")
print(f"   Documents: {stats['count']}")
print(f"   Path: {stats['path']}")

if stats['count'] == 0:
    print("\n⚠️  No documents in collection!")
    print("   Run: python load_documents.py")
    print("   This will load the Module PDFs into ChromaDB.")
    sys.exit(1)

# Test queries
test_queries = [
    "What is prompt engineering?",
    "How do I use AI tools effectively?",
    "What are the ethical considerations for AI?",
]

print(f"\n{'=' * 60}")
print("🧪 Testing Queries")
print('=' * 60)

for query in test_queries:
    print(f"\n📝 User Query: {query}")
    print("-" * 60)
    
    # Get response
    response = handle_curriculum_query(query, rag)
    print(f"🤖 Socrates: {response}")
    print()