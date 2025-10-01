"""Configuration settings for the customer support chatbot."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the chatbot."""
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = "gpt-4-turbo-preview"
    OPENAI_EMBEDDING_MODEL = "text-embedding-3-small"
    
    # LangSmith Configuration
    LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
    LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT", "customer-support-chatbot")
    LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
    
    # Tracing Configuration
    LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "true").lower() == "true"
    LANGCHAIN_DEBUG = os.getenv("LANGCHAIN_DEBUG", "false").lower() == "true"
    
    # Vector Database Configuration
    CHROMA_PERSIST_DIRECTORY = "./data/chroma_db"
    
    # Knowledge Base Configuration
    KNOWLEDGE_BASE_DIRECTORY = "./data/knowledge_base"
    
    # Conversation Configuration
    MAX_CONVERSATION_HISTORY = 10
    MAX_TOKENS = 4000
    
    # Escalation Configuration
    ESCALATION_KEYWORDS = [
        "human", "agent", "representative", "manager", "supervisor",
        "complaint", "angry", "frustrated", "urgent", "emergency"
    ]
    
    @classmethod
    def validate(cls):
        """Validate that all required environment variables are set."""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        if cls.LANGCHAIN_TRACING_V2 and not cls.LANGSMITH_API_KEY:
            print("Warning: LANGSMITH_API_KEY not set, tracing will be disabled")
        
        return True
