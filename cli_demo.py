"""Command-line interface demo for the customer support chatbot."""

import os
import sys
import uuid
from datetime import datetime

def main():
    """Run a simple command-line demo."""
    print("Customer Support Chatbot - Command Line Demo")
    print("=" * 50)
    print("Type 'quit' to exit, 'help' for commands")
    print()
    
    try:
        from models import Conversation, Message, MessageRole, ConversationState
        from knowledge_base import KnowledgeBase
        
        # Initialize knowledge base
        print("Initializing chatbot...")
        kb = KnowledgeBase()
        kb.load_sample_data()
        print("Chatbot ready!")
        print()
        
        # Start conversation
        conversation = Conversation(
            id=str(uuid.uuid4()),
            customer_id="cli_user",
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
        print(f"Assistant: {welcome_msg.content}")
        
        while True:
            try:
                # Get user input
                user_input = input("\nYou: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("Assistant: Thank you for using our customer support. Have a great day!")
                    break
                
                if user_input.lower() == 'help':
                    print("\nAvailable commands:")
                    print("- Type your question or message")
                    print("- 'stats' - Show conversation statistics")
                    print("- 'search <query>' - Search knowledge base")
                    print("- 'quit' - Exit the demo")
                    continue
                
                if user_input.lower() == 'stats':
                    print(f"\nConversation Statistics:")
                    print(f"  Messages: {len(conversation.messages)}")
                    print(f"  State: {conversation.state.value}")
                    print(f"  Duration: {(datetime.now() - conversation.created_at).total_seconds():.1f} seconds")
                    continue
                
                if user_input.lower().startswith('search '):
                    query = user_input[7:].strip()
                    if query:
                        print(f"\nSearching knowledge base for: '{query}'")
                        faq_results = kb.search_faq(query, limit=3)
                        kb_results = kb.search_knowledge(query, limit=2)
                        
                        if faq_results:
                            print("FAQ Results:")
                            for result in faq_results:
                                print(f"  Q: {result['question']}")
                                print(f"  A: {result['answer']}")
                                print(f"  Confidence: {result['confidence']:.2f}")
                                print()
                        
                        if kb_results:
                            print("Knowledge Base Results:")
                            for result in kb_results:
                                print(f"  Title: {result['title']}")
                                print(f"  Content: {result['content'][:150]}...")
                                print(f"  Confidence: {result['confidence']:.2f}")
                                print()
                        
                        if not faq_results and not kb_results:
                            print("No relevant information found.")
                    continue
                
                if not user_input:
                    continue
                
                # Add user message
                user_msg = Message(
                    id=str(uuid.uuid4()),
                    role=MessageRole.USER,
                    content=user_input,
                    timestamp=datetime.now()
                )
                conversation.add_message(user_msg)
                
                # Search knowledge base for response
                faq_results = kb.search_faq(user_input, limit=1)
                
                if faq_results and faq_results[0]['confidence'] > 0.7:
                    # High confidence FAQ match
                    best_faq = faq_results[0]
                    response = best_faq['answer']
                    confidence = best_faq['confidence']
                    
                    # Add assistant response
                    assistant_msg = Message(
                        id=str(uuid.uuid4()),
                        role=MessageRole.ASSISTANT,
                        content=response,
                        timestamp=datetime.now()
                    )
                    conversation.add_message(assistant_msg)
                    
                    print(f"Assistant: {response}")
                    print(f"(Confidence: {confidence:.2f})")
                
                else:
                    # Check for escalation keywords
                    escalation_keywords = ["human", "agent", "representative", "manager", "angry", "frustrated", "urgent"]
                    needs_escalation = any(keyword in user_input.lower() for keyword in escalation_keywords)
                    
                    if needs_escalation:
                        response = "I understand you'd like to speak with a human agent. I'm transferring you to our support team. A ticket has been created and an agent will be with you shortly."
                        conversation.state = ConversationState.ESCALATED
                        
                        # Create support ticket
                        from models import SupportTicket
                        ticket = SupportTicket(
                            id=str(uuid.uuid4()),
                            conversation_id=conversation.id,
                            customer_id=conversation.customer_id,
                            priority="medium",
                            category="general",
                            description=f"Customer requested human assistance: {user_input}",
                            status="open"
                        )
                        
                        print(f"Assistant: {response}")
                        print(f"Support ticket created: {ticket.id}")
                        
                    else:
                        # Generic helpful response
                        response = "I'd be happy to help you with that. Let me search our knowledge base for the most relevant information."
                        
                        # Try knowledge base search
                        kb_results = kb.search_knowledge(user_input, limit=1)
                        if kb_results and kb_results[0]['confidence'] > 0.5:
                            kb_result = kb_results[0]
                            response += f" Based on our knowledge base: {kb_result['title']} - {kb_result['content'][:200]}..."
                        
                        response += " If you need more specific help, please let me know or ask to speak with a human agent."
                        
                        # Add assistant response
                        assistant_msg = Message(
                            id=str(uuid.uuid4()),
                            role=MessageRole.ASSISTANT,
                            content=response,
                            timestamp=datetime.now()
                        )
                        conversation.add_message(assistant_msg)
                        
                        print(f"Assistant: {response}")
            
            except KeyboardInterrupt:
                print("\n\nAssistant: Thank you for using our customer support. Have a great day!")
                break
            except Exception as e:
                print(f"Error: {str(e)}")
        
        # Show final statistics
        print(f"\nFinal Conversation Statistics:")
        print(f"  Total messages: {len(conversation.messages)}")
        print(f"  Final state: {conversation.state.value}")
        print(f"  Duration: {(datetime.now() - conversation.created_at).total_seconds():.1f} seconds")
        
    except ImportError as e:
        print(f"Import Error: {e}")
        print("Please install required packages: pip install -r requirements.txt")
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
