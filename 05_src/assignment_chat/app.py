"""
Socrates - AI Learning Assistant
Phase 1: Basic chat interface with memory
"""

import gradio as gr
from openai import OpenAI
from dotenv import load_dotenv
import os
from pathlib import Path

# Load environment variables from parent directory
parent_dir = Path(__file__).parent.parent  # Go up to 05_src/
env_path = parent_dir / ".env"
secrets_path = parent_dir / ".secrets"

# Try loading .env first, then .secrets
load_dotenv(env_path)
load_dotenv(secrets_path)  # This will also work if you use .secrets

# Initialize OpenAI client
client = OpenAI()

# Rest of your code stays the same...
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


def chat_function(message, history):
    """
    Main chat function that processes user messages.
    
    Args:
        message: Current user message
        history: List of [user_msg, bot_msg] pairs from previous conversation
    
    Returns:
        Bot's response as a string
    """
    
    # Build conversation history for OpenAI API
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    # Add conversation history
    for user_msg, bot_msg in history:
        messages.append({"role": "user", "content": user_msg})
        messages.append({"role": "assistant", "content": bot_msg})
    
    # Add current message
    messages.append({"role": "user", "content": message})
    
    # Call OpenAI API
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.7,
        max_tokens=500
    )
    
    return response.choices[0].message.content


# Create Gradio interface
demo = gr.ChatInterface(
    fn=chat_function,
    title="🎓 Socrates - AI Learning Assistant",
    description="Your witty, intelligent tutor for AI concepts. Ask me anything about AI, ML, or data science!",
    examples=[
        "What is gradient descent?",
        "Explain neural networks like I'm 5",
        "What's the difference between supervised and unsupervised learning?"
    ],
)


if __name__ == "__main__":
    demo.launch(share=False)