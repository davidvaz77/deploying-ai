"""
Socrates - AI Learning Assistant
Final Integrated Version with All Services
"""

import gradio as gr
from openai import OpenAI
from dotenv import load_dotenv
import os
from pathlib import Path

# Import our services
import sys
sys.path.append(str(Path(__file__).parent))

from services.wikipedia_service import handle_wikipedia_query
from services.rag_service import CurriculumRAG, handle_curriculum_query
from services.web_search_service import handle_web_search_query
from utils.router import route_query
from utils.guardrails import apply_guardrails

# Load environment variables from parent directory
parent_dir = Path(__file__).parent.parent  # Go up to 05_src/
env_path = parent_dir / ".env"
secrets_path = parent_dir / ".secrets"

load_dotenv(env_path)
load_dotenv(secrets_path)

# Initialize OpenAI client
client = OpenAI()

# Initialize RAG system (load once at startup)
print("🚀 Initializing Socrates AI Learning Assistant...")
rag_system = CurriculumRAG()
print(f"✅ RAG system loaded with {rag_system.get_collection_stats()['count']} documents")

# System prompt - defines the bot's personality
SYSTEM_PROMPT = """You are Socrates, an AI learning assistant specializing in AI, data science, and machine learning concepts.

Your personality:
- Witty and engaging
- Intelligent and knowledgeable  
- Empathetic and patient
- Uses humor appropriately
- Employs Socratic questioning to help students learn

Your teaching style:
- Ask questions to guide learning
- Break complex concepts into simple parts
- Use analogies and examples
- Encourage critical thinking
- Celebrate student insights

You are enthusiastic about helping students understand AI concepts deeply, not just memorize facts."""


def process_query(message: str, history: list) -> str:
    """
    Process user query through the complete pipeline:
    1. Apply guardrails
    2. Route to appropriate service
    3. Get response
    4. Return to user
    
    Args:
        message: Current user message
        history: Conversation history (list of [user_msg, bot_msg] pairs)
    
    Returns:
        Bot's response as string
    """
    
    # Step 1: Apply Guardrails
    is_safe, guardrail_response = apply_guardrails(message)
    
    if not is_safe:
        # Query blocked by guardrails
        return guardrail_response
    
    # Step 2: Route Query
    route = route_query(message)
    
    # Step 3: Handle Based on Route
    try:
        if route == "wikipedia":
            # Use Wikipedia service
            response = handle_wikipedia_query(message)
            
        elif route == "rag":
            # Use RAG service (course materials)
            response = handle_curriculum_query(message, rag_system)
            
        elif route == "web_search":
            # Use Web Search service
            response = handle_web_search_query(message)
            
        else:  # route == "general"
            # Handle general conversation with base LLM
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            
            # Add conversation history
            for user_msg, bot_msg in history:
                messages.append({"role": "user", "content": user_msg})
                messages.append({"role": "assistant", "content": bot_msg})
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            # Call OpenAI
            completion = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )
            
            response = completion.choices[0].message.content
        
        return response
    
    except Exception as e:
        # Error handling
        return f"I encountered an error while processing your request: {str(e)}. Could you try rephrasing your question?"


# Create Gradio interface
demo = gr.ChatInterface(
    fn=process_query,
    title="🎓 Socrates - AI Learning Assistant",
    description="""Your witty, intelligent tutor for AI concepts!

I can help you with:
📖 **General AI Concepts** - Ask me to explain terms and ideas
📚 **Course Materials** - Questions about what we learned in the modules
🌐 **Current AI Trends** - Recent developments in the field

Try asking me something!""",
    examples=[
        "What is gradient descent?",
        "What did we learn in Module 3?",
        "What are recent trends in AI?",
        "Explain neural networks like I'm 5",
    ]
)


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🎓 Socrates AI Learning Assistant")
    print("=" * 60)
    print("✅ All services initialized")
    print("✅ Router active")
    print("✅ Guardrails active")
    print(f"✅ RAG system: {rag_system.get_collection_stats()['count']} documents")
    print("\n🚀 Starting Gradio interface...")
    print("=" * 60 + "\n")
    
    demo.launch(share=False)