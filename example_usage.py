"""Example usage of the customer support chatbot."""

import os
import asyncio
from chatbot import CustomerSupportChatbot
from models import MessageRole

def main():
    """Demonstrate the chatbot functionality."""
    print("🤖 Customer Support Chatbot Demo")
    print("=" * 50)
    
    # Initialize the chatbot
    chatbot = CustomerSupportChatbot()
    
    # Start a new conversation
    print("\n📞 Starting new conversation...")
    conversation = chatbot.start_conversation(customer_id="demo_customer_001")
    print(f"Conversation ID: {conversation.id}")
    
    # Example conversation flow
    demo_messages = [
        "Hello, I need help with my account",
        "How do I reset my password?",
        "What are your business hours?",
        "I'm having trouble logging in",
        "Can I speak to a human agent?",
        "Thank you for your help!"
    ]
    
    print(f"\n💬 Processing {len(demo_messages)} demo messages...")
    
    for i, message in enumerate(demo_messages, 1):
        print(f"\n--- Message {i} ---")
        print(f"👤 User: {message}")
        
        try:
            # Process the message
            result = chatbot.process_message(conversation.id, message)
            
            print(f"🤖 Assistant: {result['response']}")
            print(f"📊 Confidence: {result['confidence_score']:.2f}")
            print(f"🔍 State: {result['conversation_state']}")
            print(f"🎫 Needs Human: {result['needs_human']}")
            
            if result.get('ticket_id'):
                print(f"🎫 Ticket Created: {result['ticket_id']}")
            
            if result['knowledge_results']:
                print(f"📚 Knowledge Sources: {len(result['knowledge_results'])}")
                for kb_result in result['knowledge_results'][:2]:  # Show first 2
                    if kb_result['type'] == 'faq':
                        print(f"   - FAQ: {kb_result['question']}")
                    else:
                        print(f"   - Knowledge: {kb_result['title']}")
        
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    # Show conversation analytics
    print(f"\n📈 Conversation Analytics:")
    analytics = chatbot.get_conversation_analytics(conversation.id)
    print(f"   Total Messages: {analytics['total_messages']}")
    print(f"   Conversation State: {analytics['conversation_state']}")
    print(f"   Duration: {analytics['duration_seconds']:.1f} seconds")
    
    # Show system analytics
    print(f"\n🏢 System Analytics:")
    system_analytics = chatbot.get_system_analytics()
    print(f"   Total Conversations: {system_analytics['total_conversations']}")
    print(f"   Active Conversations: {system_analytics['active_conversations']}")
    print(f"   Open Tickets: {system_analytics['open_tickets']}")
    print(f"   Avg Messages/Conversation: {system_analytics['average_messages_per_conversation']}")
    
    # Demonstrate knowledge base search
    print(f"\n🔍 Knowledge Base Search Demo:")
    search_queries = [
        "password reset",
        "business hours",
        "billing information",
        "account security"
    ]
    
    for query in search_queries:
        print(f"\nSearching for: '{query}'")
        results = chatbot.search_knowledge_base(query)
        
        print(f"   FAQ Results: {len(results['faq_results'])}")
        for result in results['faq_results']:
            print(f"     - {result['question']} (confidence: {result['confidence']:.2f})")
        
        print(f"   Knowledge Results: {len(results['knowledge_results'])}")
        for result in results['knowledge_results']:
            print(f"     - {result['title']} (confidence: {result['confidence']:.2f})")
    
    # Demonstrate FAQ addition
    print(f"\n➕ Adding New FAQ Demo:")
    new_faq_id = chatbot.add_faq(
        question="How do I contact support?",
        answer="You can contact our support team through the chat interface, email at support@example.com, or phone at 1-800-SUPPORT.",
        category="contact",
        keywords=["contact", "support", "email", "phone", "help"]
    )
    print(f"   New FAQ added with ID: {new_faq_id}")
    
    # Test the new FAQ
    print(f"\n🧪 Testing New FAQ:")
    test_result = chatbot.process_message(conversation.id, "How can I contact support?")
    print(f"   Response: {test_result['response']}")
    
    print(f"\n✅ Demo completed successfully!")
    print(f"🎯 The chatbot is ready for production use!")

def interactive_demo():
    """Interactive demo where user can chat with the bot."""
    print("🤖 Interactive Customer Support Chatbot")
    print("=" * 50)
    print("Type 'quit' to exit, 'new' to start a new conversation")
    
    # Initialize the chatbot
    chatbot = CustomerSupportChatbot()
    
    # Start initial conversation
    conversation = chatbot.start_conversation(customer_id="interactive_user")
    print(f"Conversation started with ID: {conversation.id}")
    print(f"Assistant: {conversation.messages[0].content}")
    
    while True:
        try:
            # Get user input
            user_input = input("\n👤 You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("👋 Goodbye!")
                break
            
            if user_input.lower() == 'new':
                conversation = chatbot.start_conversation(customer_id="interactive_user")
                print(f"\n🆕 New conversation started: {conversation.id}")
                print(f"Assistant: {conversation.messages[0].content}")
                continue
            
            if not user_input:
                continue
            
            # Process message
            result = chatbot.process_message(conversation.id, user_input)
            
            # Display response
            print(f"🤖 Assistant: {result['response']}")
            
            # Show additional info
            if result['needs_human']:
                print("🚨 This conversation has been escalated to a human agent")
            
            if result.get('ticket_id'):
                print(f"🎫 Support ticket created: {result['ticket_id']}")
            
            print(f"📊 Confidence: {result['confidence_score']:.2f}")
        
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    # Check if we should run interactive demo
    if len(os.sys.argv) > 1 and os.sys.argv[1] == "--interactive":
        interactive_demo()
    else:
        main()
