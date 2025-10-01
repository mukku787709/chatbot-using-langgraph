"""Working demo of the customer support chatbot."""

import os
import sys
import uuid
from datetime import datetime

def main():
    """Demonstrate the chatbot functionality."""
    print("Customer Support Chatbot Demo")
    print("=" * 50)
    
    try:
        # Import required modules
        from models import Message, MessageRole, Conversation, ConversationState
        from knowledge_base import KnowledgeBase
        from config import Config
        
        print("Successfully imported modules")
        
        # Initialize knowledge base
        print("\nInitializing knowledge base...")
        kb = KnowledgeBase()
        print("Knowledge base initialized!")
        
        # Load sample data
        print("Loading sample data...")
        kb.load_sample_data()
        print("Sample data loaded!")
        
        # Test knowledge base search
        print("\nTesting knowledge base search...")
        search_queries = [
            "password reset",
            "business hours", 
            "billing information"
        ]
        
        for query in search_queries:
            print(f"\nSearching for: '{query}'")
            faq_results = kb.search_faq(query, limit=2)
            kb_results = kb.search_knowledge(query, limit=2)
            
            print(f"FAQ Results: {len(faq_results)}")
            for result in faq_results:
                print(f"  - {result['question']} (confidence: {result['confidence']:.2f})")
                print(f"    Answer: {result['answer'][:100]}...")
            
            print(f"Knowledge Results: {len(kb_results)}")
            for result in kb_results:
                print(f"  - {result['title']} (confidence: {result['confidence']:.2f})")
                print(f"    Content: {result['content'][:100]}...")
        
        # Test conversation creation
        print("\nTesting conversation creation...")
        conversation = Conversation(
            id=str(uuid.uuid4()),
            customer_id="demo_user",
            state=ConversationState.ACTIVE
        )
        
        # Add welcome message
        welcome_msg = Message(
            id=str(uuid.uuid4()),
            role=MessageRole.ASSISTANT,
            content="Hello! I'm your customer support assistant. How can I help you today?",
            timestamp=datetime.now()
        )
        conversation.add_message(welcome_msg)
        
        print(f"Conversation created with ID: {conversation.id}")
        print(f"Welcome message: {welcome_msg.content}")
        
        # Add user messages
        user_messages = [
            "Hello, I need help with my account",
            "How do I reset my password?",
            "What are your business hours?",
            "I want to speak to a human agent"
        ]
        
        print(f"\nAdding {len(user_messages)} user messages...")
        for i, msg_content in enumerate(user_messages, 1):
            user_msg = Message(
                id=str(uuid.uuid4()),
                role=MessageRole.USER,
                content=msg_content,
                timestamp=datetime.now()
            )
            conversation.add_message(user_msg)
            print(f"  {i}. {msg_content}")
        
        # Show conversation stats
        print(f"\nConversation Statistics:")
        print(f"  Total messages: {len(conversation.messages)}")
        print(f"  State: {conversation.state.value}")
        print(f"  Created: {conversation.created_at}")
        print(f"  Updated: {conversation.updated_at}")
        
        # Test FAQ addition
        print(f"\nTesting FAQ addition...")
        from models import FAQ
        new_faq = FAQ(
            id=str(uuid.uuid4()),
            question="How do I contact support?",
            answer="You can contact our support team through email, phone, or chat.",
            category="contact",
            keywords=["contact", "support", "help"]
        )
        faq_id = kb.add_faq(new_faq)
        print(f"New FAQ added with ID: {faq_id}")
        
        # Test knowledge item addition
        print(f"\nTesting knowledge item addition...")
        from models import KnowledgeBaseItem
        new_kb = KnowledgeBaseItem(
            id=str(uuid.uuid4()),
            title="Getting Started Guide",
            content="This is a comprehensive guide to help you get started with our service.",
            category="guide",
            tags=["getting started", "guide", "tutorial"]
        )
        kb_id = kb.add_knowledge_item(new_kb)
        print(f"New knowledge item added with ID: {kb_id}")
        
        print(f"\nDemo completed successfully!")
        print(f"All core components are working correctly!")
        
    except ImportError as e:
        print(f"Import Error: {e}")
        print("Please install required packages: pip install -r requirements.txt")
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
