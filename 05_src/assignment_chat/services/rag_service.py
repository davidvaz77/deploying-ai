"""
Curriculum RAG Service
Semantic search over course materials using ChromaDB
"""

import os
from pathlib import Path
from typing import List, Dict
import chromadb
from chromadb.config import Settings
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
parent_dir = Path(__file__).parent.parent.parent  # Go up to 05_src/
env_path = parent_dir / ".env"
secrets_path = parent_dir / ".secrets"

load_dotenv(env_path)
load_dotenv(secrets_path)

client = OpenAI()


class CurriculumRAG:
    """
    RAG system for searching course curriculum documents
    """
    
    def __init__(self, chroma_path="./data/chroma_db"):
        """
        Initialize the RAG system
        
        Args:
            chroma_path: Path to ChromaDB persistent storage
        """
        self.chroma_path = chroma_path
        self.collection_name = "curriculum"
        
        # Initialize ChromaDB client with persistence
        self.chroma_client = chromadb.PersistentClient(path=chroma_path)
        
        # Get or create collection
        self.collection = self.chroma_client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "AI Deployment Course Curriculum"}
        )
        
        print(f"✅ ChromaDB initialized at: {chroma_path}")
        print(f"📚 Collection '{self.collection_name}' loaded")
        print(f"📊 Current documents in collection: {self.collection.count()}")
    
    
    def create_embedding(self, text: str) -> List[float]:
        """
        Create embedding for a text using OpenAI
        
        Args:
            text: Text to embed
        
        Returns:
            Embedding vector as list of floats
        """
        response = client.embeddings.create(
            model="text-embedding-3-small",  # Cost-effective embedding model
            input=text
        )
        return response.data[0].embedding
    
    
    def add_document(self, text: str, metadata: Dict, doc_id: str):
        """
        Add a document to the collection
        
        Args:
            text: Document text content
            metadata: Dictionary with metadata (source, module, etc.)
            doc_id: Unique identifier for the document
        """
        
        # Create embedding
        embedding = self.create_embedding(text)
        
        # Add to collection
        self.collection.add(
            embeddings=[embedding],
            documents=[text],
            metadatas=[metadata],
            ids=[doc_id]
        )
    
    
    def search(self, query: str, n_results: int = 3) -> List[Dict]:
        """
        Search the curriculum for relevant content
        
        Args:
            query: User's search query
            n_results: Number of results to return
        
        Returns:
            List of dictionaries with document content and metadata
        """
        
        # Create query embedding
        query_embedding = self.create_embedding(query)
        
        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Format results
        formatted_results = []
        if results['documents'] and len(results['documents']) > 0:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                    'distance': results['distances'][0][i] if results['distances'] else None
                })
        
        return formatted_results
    
    
    def get_collection_stats(self) -> Dict:
        """
        Get statistics about the collection
        
        Returns:
            Dictionary with collection statistics
        """
        return {
            'count': self.collection.count(),
            'name': self.collection_name,
            'path': self.chroma_path
        }


def transform_rag_response(search_results: List[Dict], user_query: str) -> str:
    """
    Transform RAG search results into an educational response
    
    Args:
        search_results: List of search results from ChromaDB
        user_query: Original user question
    
    Returns:
        Transformed educational response
    """
    
    if not search_results:
        return "I couldn't find information about that in our course materials. Could you rephrase your question or ask about a different topic?"
    
    # Prepare context from search results
    context = "\n\n".join([
        f"Source: {result['metadata'].get('source', 'Unknown')}\n{result['content']}"
        for result in search_results
    ])
    
    # Create prompt for transformation
    system_prompt = """You are Socrates, a witty and intelligent AI learning assistant for an AI Deployment course.

Your task: Answer the student's question using the provided course materials.

Style:
- Reference the specific modules/sources when relevant
- Break down complex concepts clearly
- Use examples and analogies
- Ask follow-up questions to encourage deeper understanding
- Be enthusiastic about the material

Important: Base your answer on the PROVIDED COURSE MATERIALS. Don't make up information."""

    user_prompt = f"""Student's question: "{user_query}"

Relevant course materials:
{context}

Provide an educational response that:
1. Directly answers their question using the course materials
2. References which module/source the information comes from
3. Explains concepts clearly
4. Maybe asks a follow-up question to deepen understanding

Keep it concise (2-3 paragraphs)."""

    # Call OpenAI to transform
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7,
        max_tokens=500
    )
    
    return response.choices[0].message.content


def handle_curriculum_query(query: str, rag_system: CurriculumRAG) -> str:
    """
    Main function to handle curriculum-based queries
    
    Args:
        query: User's question
        rag_system: Initialized CurriculumRAG instance
    
    Returns:
        Educational response based on course materials
    """
    
    # Search curriculum
    results = rag_system.search(query, n_results=3)
    
    # Transform response
    response = transform_rag_response(results, query)
    
    return response


# For testing
if __name__ == "__main__":
    print("🧪 Testing Curriculum RAG Service")
    print("=" * 60)
    
    # Initialize RAG system
    rag = CurriculumRAG()
    
    # Show stats
    stats = rag.get_collection_stats()
    print(f"\n📊 Collection Stats:")
    print(f"   Documents: {stats['count']}")
    print(f"   Path: {stats['path']}")
    
    # If no documents, show message
    if stats['count'] == 0:
        print("\n⚠️  No documents loaded yet!")
        print("   Run the document loader script first to add course materials.")