"""Simple demo without emojis to avoid encoding issues."""

import os
import sys

def main():
    """Demonstrate the chatbot functionality without emojis."""
    print("Customer Support Chatbot Demo")
    print("=" * 50)
    
    try:
        # Try to import the chatbot
        from chatbot import CustomerSupportChatbot
        print("Successfully imported chatbot modules")
        
        # Initialize the chatbot
        print("\nInitializing chatbot...")
        chatbot = CustomerSupportChatbot()
        print("Chatbot initialized successfully!")
        
        # Start a new conversation
        print("\nStarting new conversation...")
        conversation = chatbot.start_conversation(customer_id="demo_customer_001")
        print(f"Conversation ID: {conversation.id}")
        
        # Example conversation flow
        demo_messages = [
            "Hello, I need help with my account",
            "How do I reset my password?",
            "What are your business hours?",
            "Can I speak to a human agent?"
        ]
        
        print(f"\nProcessing {len(demo_messages)} demo messages...")
        
        for i, message in enumerate(demo_messages, 1):
            print(f"\n--- Message {i} ---")
            print(f"User: {message}")
            
            try:
                # Process the message
                result = chatbot.process_message(conversation.id, message)
                
                print(f"Assistant: {result['response']}")
                print(f"Confidence: {result['confidence_score']:.2f}")
                print(f"State: {result['conversation_state']}")
                print(f"Needs Human: {result['needs_human']}")
                
                if result.get('ticket_id'):
                    print(f"Ticket Created: {result['ticket_id']}")
                
            except Exception as e:
                print(f"Error: {str(e)}")
        
        # Show conversation analytics
        print(f"\nConversation Analytics:")
        analytics = chatbot.get_conversation_analytics(conversation.id)
        print(f"   Total Messages: {analytics['total_messages']}")
        print(f"   Conversation State: {analytics['conversation_state']}")
        print(f"   Duration: {analytics['duration_seconds']:.1f} seconds")
        
        # Show system analytics
        print(f"\nSystem Analytics:")
        system_analytics = chatbot.get_system_analytics()
        print(f"   Total Conversations: {system_analytics['total_conversations']}")
        print(f"   Active Conversations: {system_analytics['active_conversations']}")
        print(f"   Open Tickets: {system_analytics['open_tickets']}")
        
        print(f"\nDemo completed successfully!")
        
    except ImportError as e:
        print(f"Import Error: {e}")
        print("Please install required packages: pip install -r requirements.txt")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()
