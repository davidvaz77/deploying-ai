"""
Document Loader for Curriculum RAG
Loads course PDFs and adds them to ChromaDB
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from services.rag_service import CurriculumRAG

# Try to import PDF loader
try:
    from pypdf import PdfReader
except ImportError:
    print("⚠️  pypdf not installed. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pypdf", "--break-system-packages"])
    from pypdf import PdfReader


def load_pdf(pdf_path: str) -> str:
    """
    Extract text from a PDF file
    
    Args:
        pdf_path: Path to PDF file
    
    Returns:
        Extracted text as string
    """
    try:
        reader = PdfReader(pdf_path)
        text = ""
        
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        return text.strip()
    
    except Exception as e:
        print(f"❌ Error loading {pdf_path}: {e}")
        return ""


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list:
    """
    Split text into overlapping chunks
    
    Args:
        text: Full text to chunk
        chunk_size: Size of each chunk in characters
        overlap: Overlap between chunks
    
    Returns:
        List of text chunks
    """
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        
        # Try to break at a sentence or paragraph
        if end < len(text):
            # Find last period or newline in chunk
            last_period = chunk.rfind('.')
            last_newline = chunk.rfind('\n')
            break_point = max(last_period, last_newline)
            
            if break_point > chunk_size * 0.5:  # Only break if not too early
                chunk = chunk[:break_point + 1]
                end = start + len(chunk)
        
        chunks.append(chunk.strip())
        start = end - overlap
    
    return [c for c in chunks if len(c) > 100]  # Filter out tiny chunks


def load_curriculum_documents():
    """
    Load all curriculum PDFs from the project folder
    """
    
    print("📚 Loading Curriculum Documents")
    print("=" * 60)
    
    # Initialize RAG system
    rag = CurriculumRAG()
    
    # Check if already loaded
    if rag.get_collection_stats()['count'] > 0:
        print(f"\n⚠️  Collection already has {rag.get_collection_stats()['count']} documents!")
        response = input("Do you want to clear and reload? (yes/no): ")
        if response.lower() == 'yes':
            # Delete and recreate collection
            rag.chroma_client.delete_collection(rag.collection_name)
            rag.collection = rag.chroma_client.create_collection(
                name=rag.collection_name,
                metadata={"description": "AI Deployment Course Curriculum"}
            )
            print("✅ Collection cleared!")
        else:
            print("Keeping existing documents.")
            return
    
    # Path to project documents
    # First, try local documents folder
    project_path = Path(__file__).parent / "documents"
    
    # If that doesn't exist, try project folder structure
    if not project_path.exists():
        project_path = Path(__file__).parent.parent.parent.parent / "mnt" / "project"
    
    # If still not found, ask user
    if not project_path.exists():
        print(f"\n❌ Documents folder not found!")
        print("\n💡 Please specify where your Module PDFs are located:")
        custom_path = input("Enter path to your course PDFs: ")
        if custom_path:
            project_path = Path(custom_path)
        else:
            print("❌ Cannot proceed without documents.")
            return
    
    # List of module PDFs to load
    module_files = [
        "Module 1- Introduction to AI (1).pdf",
        "Module 2- Maximize Productivity With AI Tools (1).pdf",
        "Module 3- Discover the Art of Prompting (1).pdf",
        "Module 4 - Use AI Responsibly.pdf",
        "Module 5 - Stay Ahead of the AI Curve.pdf",
    ]
    
    print(f"\n📁 Looking for documents in: {project_path}")
    print(f"📄 Target files: {len(module_files)} modules")
    
    # Load each document
    total_chunks = 0
    
    for filename in module_files:
        file_path = project_path / filename
        
        if not file_path.exists():
            print(f"\n⚠️  File not found: {filename}")
            continue
        
        print(f"\n📖 Loading: {filename}")
        
        # Extract text
        text = load_pdf(str(file_path))
        
        if not text:
            print(f"   ❌ No text extracted")
            continue
        
        print(f"   ✅ Extracted {len(text)} characters")
        
        # Chunk the text
        chunks = chunk_text(text, chunk_size=1000, overlap=200)
        print(f"   📊 Created {len(chunks)} chunks")
        
        # Add each chunk to ChromaDB
        for i, chunk in enumerate(chunks):
            doc_id = f"{filename.replace(' ', '_').replace('(', '').replace(')', '')}_chunk_{i}"
            
            # Extract module number (handle both "Module 1-" and "Module_1_" formats)
            module_num = "Unknown"
            if "Module" in filename:
                # Try to extract number after "Module"
                parts = filename.split()
                for j, part in enumerate(parts):
                    if part.lower() == "module" and j + 1 < len(parts):
                        # Get next part and extract digits
                        module_num = ''.join(filter(str.isdigit, parts[j + 1]))
                        break
            
            metadata = {
                "source": filename,
                "module": module_num,
                "chunk_index": i,
                "total_chunks": len(chunks)
            }
            
            rag.add_document(chunk, metadata, doc_id)
        
        total_chunks += len(chunks)
        print(f"   ✅ Added to database")
    
    print(f"\n{'=' * 60}")
    print(f"✅ Loading Complete!")
    print(f"📊 Total chunks added: {total_chunks}")
    print(f"📚 Total documents in collection: {rag.get_collection_stats()['count']}")


if __name__ == "__main__":
    load_curriculum_documents()