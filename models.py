"""Data models for the customer support chatbot."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class MessageRole(str, Enum):
    """Message roles in a conversation."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class MessageType(str, Enum):
    """Types of messages in the conversation."""
    GREETING = "greeting"
    QUESTION = "question"
    COMPLAINT = "complaint"
    ESCALATION = "escalation"
    RESOLUTION = "resolution"
    GOODBYE = "goodbye"

class ConversationState(str, Enum):
    """States of the conversation."""
    ACTIVE = "active"
    ESCALATED = "escalated"
    RESOLVED = "resolved"
    CLOSED = "closed"

class Message(BaseModel):
    """Represents a message in the conversation."""
    id: str = Field(..., description="Unique message ID")
    role: MessageRole = Field(..., description="Role of the message sender")
    content: str = Field(..., description="Content of the message")
    timestamp: datetime = Field(default_factory=datetime.now, description="When the message was sent")
    message_type: Optional[MessageType] = Field(None, description="Type of message")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

class Conversation(BaseModel):
    """Represents a customer support conversation."""
    id: str = Field(..., description="Unique conversation ID")
    customer_id: Optional[str] = Field(None, description="Customer identifier")
    state: ConversationState = Field(default=ConversationState.ACTIVE, description="Current conversation state")
    messages: List[Message] = Field(default_factory=list, description="Messages in the conversation")
    created_at: datetime = Field(default_factory=datetime.now, description="When conversation was created")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional conversation metadata")
    
    def add_message(self, message: Message):
        """Add a message to the conversation."""
        self.messages.append(message)
        self.updated_at = datetime.now()
    
    def get_recent_messages(self, count: int = 10) -> List[Message]:
        """Get the most recent messages from the conversation."""
        return self.messages[-count:]

class SupportTicket(BaseModel):
    """Represents a support ticket for escalation."""
    id: str = Field(..., description="Unique ticket ID")
    conversation_id: str = Field(..., description="Related conversation ID")
    customer_id: Optional[str] = Field(None, description="Customer identifier")
    priority: str = Field(default="medium", description="Ticket priority")
    category: str = Field(..., description="Issue category")
    description: str = Field(..., description="Issue description")
    status: str = Field(default="open", description="Ticket status")
    created_at: datetime = Field(default_factory=datetime.now, description="When ticket was created")
    assigned_to: Optional[str] = Field(None, description="Assigned agent")
    resolution: Optional[str] = Field(None, description="Resolution details")

class FAQ(BaseModel):
    """Represents a FAQ item."""
    id: str = Field(..., description="Unique FAQ ID")
    question: str = Field(..., description="Frequently asked question")
    answer: str = Field(..., description="Answer to the question")
    category: str = Field(..., description="FAQ category")
    keywords: List[str] = Field(default_factory=list, description="Keywords for matching")
    confidence_threshold: float = Field(default=0.8, description="Confidence threshold for auto-answering")

class KnowledgeBaseItem(BaseModel):
    """Represents an item in the knowledge base."""
    id: str = Field(..., description="Unique knowledge base item ID")
    title: str = Field(..., description="Title of the knowledge item")
    content: str = Field(..., description="Content of the knowledge item")
    category: str = Field(..., description="Knowledge base category")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    source: Optional[str] = Field(None, description="Source of the knowledge item")
    last_updated: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
