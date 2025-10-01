"""LangGraph workflow for customer support chatbot conversation routing."""

from typing import Dict, List, Any, Optional, TypedDict, Annotated
from datetime import datetime
import uuid

from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, AIMessage, SystemMessage

from models import Message, Conversation, ConversationState, MessageType, MessageRole
from knowledge_base import KnowledgeBase
from config import Config

class ConversationGraphState(TypedDict):
    """State for the conversation graph."""
    conversation_id: str
    messages: List[Message]
    current_message: str
    response: str
    needs_human: bool
    confidence_score: float
    knowledge_results: List[Dict[str, Any]]
    conversation_state: str
    metadata: Dict[str, Any]

class CustomerSupportWorkflow:
    """LangGraph workflow for handling customer support conversations."""
    
    def __init__(self):
        """Initialize the workflow."""
        self.config = Config()
        self.llm = ChatOpenAI(
            model=self.config.OPENAI_MODEL,
            temperature=0.1,
            api_key=self.config.OPENAI_API_KEY
        )
        self.knowledge_base = KnowledgeBase()
        
        # Create the graph
        self.graph = self._create_graph()
    
    def _create_graph(self) -> StateGraph:
        """Create the LangGraph workflow."""
        workflow = StateGraph(ConversationGraphState)
        
        # Add nodes
        workflow.add_node("classify_intent", self._classify_intent)
        workflow.add_node("search_knowledge", self._search_knowledge)
        workflow.add_node("generate_response", self._generate_response)
        workflow.add_node("check_escalation", self._check_escalation)
        workflow.add_node("escalate_to_human", self._escalate_to_human)
        workflow.add_node("finalize_response", self._finalize_response)
        
        # Add edges
        workflow.add_edge("classify_intent", "search_knowledge")
        workflow.add_edge("search_knowledge", "generate_response")
        workflow.add_edge("generate_response", "check_escalation")
        
        # Conditional edges
        workflow.add_conditional_edges(
            "check_escalation",
            self._should_escalate,
            {
                "escalate": "escalate_to_human",
                "continue": "finalize_response"
            }
        )
        
        workflow.add_edge("escalate_to_human", END)
        workflow.add_edge("finalize_response", END)
        
        # Set entry point
        workflow.set_entry_point("classify_intent")
        
        return workflow.compile()
    
    def _classify_intent(self, state: ConversationGraphState) -> ConversationGraphState:
        """Classify the user's intent and message type."""
        current_message = state["current_message"]
        
        # Intent classification prompt
        classification_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an intent classification system for customer support. 
            Classify the user's message into one of these categories:
            - greeting: Initial greeting or hello
            - question: Asking for information or help
            - complaint: Expressing dissatisfaction or problems
            - escalation: Requesting human agent or expressing frustration
            - goodbye: Ending the conversation
            - other: Anything else
            
            Also determine if the message contains escalation keywords that suggest the user wants to speak to a human agent.
            
            Respond with JSON format:
            {
                "message_type": "category",
                "escalation_detected": true/false,
                "confidence": 0.0-1.0,
                "keywords": ["list", "of", "key", "words"]
            }"""),
            ("human", f"User message: {current_message}")
        ])
        
        response = self.llm.invoke(classification_prompt.format_messages())
        
        try:
            import json
            classification = json.loads(response.content)
            
            # Update state
            state["metadata"]["intent_classification"] = classification
            state["metadata"]["message_type"] = classification.get("message_type", "other")
            state["needs_human"] = classification.get("escalation_detected", False)
            state["confidence_score"] = classification.get("confidence", 0.5)
            
        except json.JSONDecodeError:
            # Fallback classification
            state["metadata"]["intent_classification"] = {"message_type": "other", "escalation_detected": False}
            state["metadata"]["message_type"] = "other"
            state["needs_human"] = False
            state["confidence_score"] = 0.5
        
        return state
    
    def _search_knowledge(self, state: ConversationGraphState) -> ConversationGraphState:
        """Search the knowledge base for relevant information."""
        current_message = state["current_message"]
        
        # Search FAQ first
        faq_results = self.knowledge_base.search_faq(current_message, limit=3)
        
        # Search general knowledge base
        knowledge_results = self.knowledge_base.search_knowledge(current_message, limit=2)
        
        # Combine results
        all_results = []
        for result in faq_results:
            if result["confidence"] > 0.7:  # Only include high-confidence FAQ results
                all_results.append({
                    "type": "faq",
                    "question": result["question"],
                    "answer": result["answer"],
                    "confidence": result["confidence"],
                    "category": result["category"]
                })
        
        for result in knowledge_results:
            if result["confidence"] > 0.6:  # Lower threshold for knowledge base
                all_results.append({
                    "type": "knowledge",
                    "title": result["title"],
                    "content": result["content"],
                    "confidence": result["confidence"],
                    "category": result["category"]
                })
        
        state["knowledge_results"] = all_results
        return state
    
    def _generate_response(self, state: ConversationGraphState) -> ConversationGraphState:
        """Generate a response based on the conversation context and knowledge base."""
        current_message = state["current_message"]
        knowledge_results = state["knowledge_results"]
        messages = state["messages"]
        message_type = state["metadata"].get("message_type", "other")
        
        # Build context from knowledge results
        knowledge_context = ""
        if knowledge_results:
            knowledge_context = "\n\nRelevant Information:\n"
            for result in knowledge_results:
                if result["type"] == "faq":
                    knowledge_context += f"Q: {result['question']}\nA: {result['answer']}\n\n"
                else:
                    knowledge_context += f"{result['title']}: {result['content']}\n\n"
        
        # Build conversation history
        conversation_history = ""
        if messages:
            recent_messages = messages[-5:]  # Last 5 messages
            conversation_history = "\n\nConversation History:\n"
            for msg in recent_messages:
                conversation_history += f"{msg.role.value}: {msg.content}\n"
        
        # Create response prompt based on message type
        if message_type == "greeting":
            system_prompt = """You are a helpful customer support chatbot. The user has just greeted you. 
            Respond warmly and ask how you can help them today."""
        elif message_type == "goodbye":
            system_prompt = """You are a helpful customer support chatbot. The user is saying goodbye. 
            Respond politely and offer to help if they need anything else."""
        elif message_type == "complaint":
            system_prompt = """You are a helpful customer support chatbot. The user has a complaint. 
            Be empathetic, acknowledge their concern, and provide helpful assistance."""
        else:
            system_prompt = """You are a helpful customer support chatbot. Provide accurate, helpful, and friendly responses. 
            If you have relevant information from the knowledge base, use it to answer the question. 
            If you don't have enough information, ask clarifying questions or suggest contacting support."""
        
        response_prompt = ChatPromptTemplate.from_messages([
            ("system", f"{system_prompt}{knowledge_context}{conversation_history}"),
            ("human", current_message)
        ])
        
        response = self.llm.invoke(response_prompt.format_messages())
        state["response"] = response.content
        
        return state
    
    def _check_escalation(self, state: ConversationGraphState) -> ConversationGraphState:
        """Check if the conversation should be escalated to a human agent."""
        current_message = state["current_message"].lower()
        confidence_score = state["confidence_score"]
        knowledge_results = state["knowledge_results"]
        
        # Check for escalation keywords
        escalation_keywords = self.config.ESCALATION_KEYWORDS
        has_escalation_keywords = any(keyword in current_message for keyword in escalation_keywords)
        
        # Check if we have low confidence or no relevant knowledge
        low_confidence = confidence_score < 0.3
        no_relevant_knowledge = len(knowledge_results) == 0
        
        # Determine if escalation is needed
        should_escalate = (
            state["needs_human"] or 
            has_escalation_keywords or 
            (low_confidence and no_relevant_knowledge)
        )
        
        state["needs_human"] = should_escalate
        
        return state
    
    def _escalate_to_human(self, state: ConversationGraphState) -> ConversationGraphState:
        """Handle escalation to human agent."""
        escalation_message = """I understand you'd like to speak with a human agent. I'm transferring you to our support team who will be able to assist you better. 
        
        Your conversation has been logged and a support ticket has been created. An agent will be with you shortly.
        
        In the meantime, is there anything else I can help you with?"""
        
        state["response"] = escalation_message
        state["conversation_state"] = ConversationState.ESCALATED.value
        
        # Create support ticket (in a real implementation, this would integrate with a ticketing system)
        ticket_id = str(uuid.uuid4())
        state["metadata"]["ticket_id"] = ticket_id
        state["metadata"]["escalated_at"] = datetime.now().isoformat()
        
        return state
    
    def _finalize_response(self, state: ConversationGraphState) -> ConversationGraphState:
        """Finalize the response and update conversation state."""
        # Update conversation state
        if state["conversation_state"] != ConversationState.ESCALATED.value:
            state["conversation_state"] = ConversationState.ACTIVE.value
        
        # Add metadata
        state["metadata"]["response_generated_at"] = datetime.now().isoformat()
        state["metadata"]["knowledge_results_count"] = len(state["knowledge_results"])
        
        return state
    
    def _should_escalate(self, state: ConversationGraphState) -> str:
        """Determine if the conversation should be escalated."""
        return "escalate" if state["needs_human"] else "continue"
    
    def process_message(self, conversation: Conversation, user_message: str) -> Dict[str, Any]:
        """Process a user message through the workflow."""
        # Create initial state
        initial_state = ConversationGraphState(
            conversation_id=conversation.id,
            messages=conversation.messages,
            current_message=user_message,
            response="",
            needs_human=False,
            confidence_score=0.0,
            knowledge_results=[],
            conversation_state=conversation.state.value,
            metadata={}
        )
        
        # Run the workflow
        final_state = self.graph.invoke(initial_state)
        
        # Create response message
        response_message = Message(
            id=str(uuid.uuid4()),
            role=MessageRole.ASSISTANT,
            content=final_state["response"],
            message_type=MessageType.RESOLUTION if final_state["conversation_state"] == ConversationState.ACTIVE.value else MessageType.ESCALATION,
            metadata=final_state["metadata"]
        )
        
        return {
            "response_message": response_message,
            "conversation_state": final_state["conversation_state"],
            "needs_human": final_state["needs_human"],
            "knowledge_results": final_state["knowledge_results"],
            "confidence_score": final_state["confidence_score"],
            "metadata": final_state["metadata"]
        }
