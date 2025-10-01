"""Main chatbot class that integrates LangChain, LangGraph, and LangSmith."""

import os
import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime

from langchain_openai import ChatOpenAI
from langchain.callbacks import LangChainTracer
from langsmith import Client

from models import Conversation, Message, MessageRole, ConversationState, SupportTicket
from langgraph_workflow import CustomerSupportWorkflow
from knowledge_base import KnowledgeBase
from config import Config

class CustomerSupportChatbot:
    """Main customer support chatbot integrating LangChain, LangGraph, and LangSmith."""
    
    def __init__(self):
        """Initialize the chatbot."""
        self.config = Config()
        self.config.validate()
        
        # Initialize LangSmith client and tracer
        self.langsmith_client = None
        self.tracer = None
        if self.config.LANGSMITH_API_KEY:
            self.langsmith_client = Client(
                api_key=self.config.LANGSMITH_API_KEY,
                api_url=self.config.LANGSMITH_ENDPOINT
            )
            self.tracer = LangChainTracer(
                project_name=self.config.LANGSMITH_PROJECT,
                client=self.langsmith_client
            )
        
        # Initialize core components
        self.llm = ChatOpenAI(
            model=self.config.OPENAI_MODEL,
            temperature=0.1,
            api_key=self.config.OPENAI_API_KEY
        )
        
        self.knowledge_base = KnowledgeBase()
        self.workflow = CustomerSupportWorkflow()
        
        # In-memory conversation storage (in production, use a database)
        self.conversations: Dict[str, Conversation] = {}
        self.support_tickets: Dict[str, SupportTicket] = {}
        
        # Load sample data
        self.knowledge_base.load_sample_data()
        
        print("Customer Support Chatbot initialized successfully!")
    
    def start_conversation(self, customer_id: Optional[str] = None) -> Conversation:
        """Start a new conversation."""
        conversation_id = str(uuid.uuid4())
        
        conversation = Conversation(
            id=conversation_id,
            customer_id=customer_id,
            state=ConversationState.ACTIVE
        )
        
        # Add welcome message
        welcome_message = Message(
            id=str(uuid.uuid4()),
            role=MessageRole.ASSISTANT,
            content="Hello! I'm your customer support assistant. How can I help you today?",
            message_type="greeting"
        )
        
        conversation.add_message(welcome_message)
        self.conversations[conversation_id] = conversation
        
        return conversation
    
    def process_message(self, conversation_id: str, user_message: str) -> Dict[str, Any]:
        """Process a user message and return the response."""
        if conversation_id not in self.conversations:
            raise ValueError(f"Conversation {conversation_id} not found")
        
        conversation = self.conversations[conversation_id]
        
        # Create user message object
        user_msg = Message(
            id=str(uuid.uuid4()),
            role=MessageRole.USER,
            content=user_message,
            message_type="question"
        )
        
        # Add user message to conversation
        conversation.add_message(user_msg)
        
        # Process through workflow
        result = self.workflow.process_message(conversation, user_message)
        
        # Add assistant response to conversation
        conversation.add_message(result["response_message"])
        
        # Update conversation state
        conversation.state = ConversationState(result["conversation_state"])
        
        # Handle escalation
        if result["needs_human"]:
            ticket = self._create_support_ticket(conversation, user_message, result)
            result["ticket_id"] = ticket.id
        
        # Log to LangSmith if available
        if self.tracer:
            self._log_interaction(conversation_id, user_message, result)
        
        return {
            "conversation_id": conversation_id,
            "response": result["response_message"].content,
            "needs_human": result["needs_human"],
            "conversation_state": result["conversation_state"],
            "confidence_score": result["confidence_score"],
            "knowledge_results": result["knowledge_results"],
            "ticket_id": result.get("ticket_id"),
            "metadata": result["metadata"]
        }
    
    def _create_support_ticket(self, conversation: Conversation, user_message: str, result: Dict[str, Any]) -> SupportTicket:
        """Create a support ticket for escalated conversations."""
        ticket_id = str(uuid.uuid4())
        
        # Determine ticket category based on conversation content
        category = self._categorize_issue(user_message, result["knowledge_results"])
        
        # Determine priority
        priority = self._determine_priority(user_message, result["confidence_score"])
        
        ticket = SupportTicket(
            id=ticket_id,
            conversation_id=conversation.id,
            customer_id=conversation.customer_id,
            priority=priority,
            category=category,
            description=f"Escalated from chatbot conversation. User message: {user_message}",
            status="open"
        )
        
        self.support_tickets[ticket_id] = ticket
        return ticket
    
    def _categorize_issue(self, user_message: str, knowledge_results: List[Dict[str, Any]]) -> str:
        """Categorize the issue based on user message and knowledge results."""
        message_lower = user_message.lower()
        
        # Simple keyword-based categorization
        if any(word in message_lower for word in ["password", "login", "account", "sign"]):
            return "account"
        elif any(word in message_lower for word in ["billing", "payment", "charge", "refund", "subscription"]):
            return "billing"
        elif any(word in message_lower for word in ["bug", "error", "broken", "not working", "issue"]):
            return "technical"
        elif any(word in message_lower for word in ["feature", "request", "suggestion", "improvement"]):
            return "product"
        else:
            return "general"
    
    def _determine_priority(self, user_message: str, confidence_score: float) -> str:
        """Determine ticket priority based on message content and confidence."""
        message_lower = user_message.lower()
        
        # High priority keywords
        high_priority_words = ["urgent", "emergency", "critical", "broken", "not working", "angry", "frustrated"]
        if any(word in message_lower for word in high_priority_words):
            return "high"
        
        # Low confidence might indicate complex issues
        if confidence_score < 0.3:
            return "high"
        
        # Medium priority for most cases
        return "medium"
    
    def _log_interaction(self, conversation_id: str, user_message: str, result: Dict[str, Any]):
        """Log interaction to LangSmith for monitoring and analysis."""
        try:
            # Create a run for logging
            with self.tracer.trace_run("chatbot_interaction") as run:
                run.inputs = {
                    "conversation_id": conversation_id,
                    "user_message": user_message,
                    "needs_human": result["needs_human"],
                    "confidence_score": result["confidence_score"]
                }
                
                run.outputs = {
                    "response": result["response_message"].content,
                    "conversation_state": result["conversation_state"],
                    "knowledge_results_count": len(result["knowledge_results"]),
                    "ticket_id": result.get("ticket_id")
                }
                
                run.metadata = result["metadata"]
                
        except Exception as e:
            print(f"Failed to log interaction to LangSmith: {e}")
    
    def get_conversation_history(self, conversation_id: str) -> List[Message]:
        """Get the conversation history."""
        if conversation_id not in self.conversations:
            raise ValueError(f"Conversation {conversation_id} not found")
        
        return self.conversations[conversation_id].messages
    
    def get_support_tickets(self, customer_id: Optional[str] = None) -> List[SupportTicket]:
        """Get support tickets, optionally filtered by customer ID."""
        tickets = list(self.support_tickets.values())
        
        if customer_id:
            tickets = [ticket for ticket in tickets if ticket.customer_id == customer_id]
        
        return tickets
    
    def add_faq(self, question: str, answer: str, category: str, keywords: List[str] = None) -> str:
        """Add a new FAQ to the knowledge base."""
        from models import FAQ
        
        faq = FAQ(
            id=str(uuid.uuid4()),
            question=question,
            answer=answer,
            category=category,
            keywords=keywords or []
        )
        
        return self.knowledge_base.add_faq(faq)
    
    def add_knowledge_item(self, title: str, content: str, category: str, tags: List[str] = None) -> str:
        """Add a new knowledge base item."""
        from models import KnowledgeBaseItem
        
        item = KnowledgeBaseItem(
            id=str(uuid.uuid4()),
            title=title,
            content=content,
            category=category,
            tags=tags or []
        )
        
        return self.knowledge_base.add_knowledge_item(item)
    
    def search_knowledge_base(self, query: str, category: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """Search the knowledge base for relevant information."""
        faq_results = self.knowledge_base.search_faq(query, category)
        knowledge_results = self.knowledge_base.search_knowledge(query, category)
        
        return {
            "faq_results": faq_results,
            "knowledge_results": knowledge_results
        }
    
    def get_conversation_analytics(self, conversation_id: str) -> Dict[str, Any]:
        """Get analytics for a specific conversation."""
        if conversation_id not in self.conversations:
            raise ValueError(f"Conversation {conversation_id} not found")
        
        conversation = self.conversations[conversation_id]
        
        # Basic analytics
        total_messages = len(conversation.messages)
        user_messages = [msg for msg in conversation.messages if msg.role == MessageRole.USER]
        assistant_messages = [msg for msg in conversation.messages if msg.role == MessageRole.ASSISTANT]
        
        # Message type distribution
        message_types = {}
        for msg in conversation.messages:
            msg_type = msg.message_type or "unknown"
            message_types[msg_type] = message_types.get(msg_type, 0) + 1
        
        # Conversation duration
        duration = None
        if conversation.messages:
            start_time = conversation.messages[0].timestamp
            end_time = conversation.messages[-1].timestamp
            duration = (end_time - start_time).total_seconds()
        
        return {
            "conversation_id": conversation_id,
            "total_messages": total_messages,
            "user_messages": len(user_messages),
            "assistant_messages": len(assistant_messages),
            "conversation_state": conversation.state.value,
            "message_types": message_types,
            "duration_seconds": duration,
            "created_at": conversation.created_at.isoformat(),
            "updated_at": conversation.updated_at.isoformat()
        }
    
    def get_system_analytics(self) -> Dict[str, Any]:
        """Get system-wide analytics."""
        total_conversations = len(self.conversations)
        active_conversations = len([c for c in self.conversations.values() if c.state == ConversationState.ACTIVE])
        escalated_conversations = len([c for c in self.conversations.values() if c.state == ConversationState.ESCALATED])
        
        total_tickets = len(self.support_tickets)
        open_tickets = len([t for t in self.support_tickets.values() if t.status == "open"])
        
        # Average conversation length
        avg_messages = 0
        if total_conversations > 0:
            total_messages = sum(len(c.messages) for c in self.conversations.values())
            avg_messages = total_messages / total_conversations
        
        return {
            "total_conversations": total_conversations,
            "active_conversations": active_conversations,
            "escalated_conversations": escalated_conversations,
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "average_messages_per_conversation": round(avg_messages, 2)
        }
