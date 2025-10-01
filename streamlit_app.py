"""Streamlit web interface for the customer support chatbot."""

import streamlit as st
import uuid
from datetime import datetime
from typing import Dict, Any

from chatbot import CustomerSupportChatbot
from models import MessageRole

# Configure Streamlit page
st.set_page_config(
    page_title="Customer Support Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "chatbot" not in st.session_state:
    st.session_state.chatbot = CustomerSupportChatbot()

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []

def initialize_conversation():
    """Initialize a new conversation."""
    conversation = st.session_state.chatbot.start_conversation()
    st.session_state.conversation_id = conversation.id
    st.session_state.conversation_history = conversation.messages
    return conversation

def display_message(message):
    """Display a message in the chat interface."""
    if message.role == MessageRole.USER:
        st.chat_message("user").write(message.content)
    else:
        with st.chat_message("assistant"):
            st.write(message.content)
            
            # Show additional information for assistant messages
            if hasattr(message, 'metadata') and message.metadata:
                with st.expander("Response Details"):
                    st.json(message.metadata)

def main():
    """Main Streamlit application."""
    st.title("🤖 Customer Support Chatbot")
    st.markdown("Powered by LangChain, LangGraph, and LangSmith")
    
    # Sidebar for configuration and analytics
    with st.sidebar:
        st.header("Configuration")
        
        # Customer ID input
        customer_id = st.text_input("Customer ID (optional)", placeholder="Enter customer ID")
        
        # New conversation button
        if st.button("🆕 Start New Conversation", type="primary"):
            initialize_conversation()
            st.rerun()
        
        st.divider()
        
        # Analytics section
        st.header("Analytics")
        if st.session_state.conversation_id:
            analytics = st.session_state.chatbot.get_conversation_analytics(st.session_state.conversation_id)
            
            st.metric("Total Messages", analytics["total_messages"])
            st.metric("Conversation State", analytics["conversation_state"].title())
            
            if analytics["duration_seconds"]:
                duration_minutes = round(analytics["duration_seconds"] / 60, 1)
                st.metric("Duration (minutes)", duration_minutes)
        
        # System analytics
        system_analytics = st.session_state.chatbot.get_system_analytics()
        st.metric("Active Conversations", system_analytics["active_conversations"])
        st.metric("Open Tickets", system_analytics["open_tickets"])
        
        st.divider()
        
        # Knowledge base management
        st.header("Knowledge Base")
        
        with st.expander("Add New FAQ"):
            with st.form("add_faq"):
                faq_question = st.text_input("Question")
                faq_answer = st.text_area("Answer")
                faq_category = st.selectbox("Category", ["account", "billing", "technical", "product", "general"])
                faq_keywords = st.text_input("Keywords (comma-separated)")
                
                if st.form_submit_button("Add FAQ"):
                    keywords_list = [k.strip() for k in faq_keywords.split(",") if k.strip()]
                    faq_id = st.session_state.chatbot.add_faq(faq_question, faq_answer, faq_category, keywords_list)
                    st.success(f"FAQ added with ID: {faq_id}")
        
        with st.expander("Search Knowledge Base"):
            search_query = st.text_input("Search query")
            if st.button("Search"):
                if search_query:
                    results = st.session_state.chatbot.search_knowledge_base(search_query)
                    
                    st.subheader("FAQ Results")
                    for result in results["faq_results"]:
                        st.write(f"**Q:** {result['question']}")
                        st.write(f"**A:** {result['answer']}")
                        st.write(f"**Confidence:** {result['confidence']:.2f}")
                        st.divider()
                    
                    st.subheader("Knowledge Base Results")
                    for result in results["knowledge_results"]:
                        st.write(f"**Title:** {result['title']}")
                        st.write(f"**Content:** {result['content'][:200]}...")
                        st.write(f"**Confidence:** {result['confidence']:.2f}")
                        st.divider()
    
    # Main chat interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Chat container
        chat_container = st.container()
        
        # Initialize conversation if needed
        if st.session_state.conversation_id is None:
            conversation = initialize_conversation()
        
        # Display conversation history
        with chat_container:
            for message in st.session_state.conversation_history:
                display_message(message)
        
        # Chat input
        if prompt := st.chat_input("Type your message here..."):
            # Add user message to history
            user_message = st.session_state.chatbot.conversations[st.session_state.conversation_id].messages[-1]
            st.session_state.conversation_history.append(user_message)
            
            # Display user message
            st.chat_message("user").write(prompt)
            
            # Process message and get response
            with st.spinner("Processing your request..."):
                try:
                    result = st.session_state.chatbot.process_message(
                        st.session_state.conversation_id, 
                        prompt
                    )
                    
                    # Display assistant response
                    assistant_message = st.session_state.chatbot.conversations[st.session_state.conversation_id].messages[-1]
                    st.session_state.conversation_history.append(assistant_message)
                    
                    with st.chat_message("assistant"):
                        st.write(result["response"])
                        
                        # Show confidence score and other details
                        col_a, col_b, col_c = st.columns(3)
                        with col_a:
                            st.metric("Confidence", f"{result['confidence_score']:.2f}")
                        with col_b:
                            st.metric("State", result["conversation_state"].title())
                        with col_c:
                            if result["needs_human"]:
                                st.error("🤝 Human Escalation")
                            else:
                                st.success("✅ Automated Response")
                        
                        # Show knowledge results if available
                        if result["knowledge_results"]:
                            with st.expander("Knowledge Sources"):
                                for kb_result in result["knowledge_results"]:
                                    if kb_result["type"] == "faq":
                                        st.write(f"**FAQ:** {kb_result['question']}")
                                    else:
                                        st.write(f"**Knowledge:** {kb_result['title']}")
                                    st.write(f"Confidence: {kb_result['confidence']:.2f}")
                                    st.divider()
                        
                        # Show ticket information if escalated
                        if result.get("ticket_id"):
                            st.info(f"🎫 Support ticket created: {result['ticket_id']}")
                
                except Exception as e:
                    st.error(f"Error processing message: {str(e)}")
    
    with col2:
        # Conversation management
        st.header("Conversation Management")
        
        if st.session_state.conversation_id:
            # Current conversation info
            conversation = st.session_state.chatbot.conversations[st.session_state.conversation_id]
            
            st.write(f"**Conversation ID:** {conversation.id[:8]}...")
            st.write(f"**Customer ID:** {conversation.customer_id or 'Anonymous'}")
            st.write(f"**State:** {conversation.state.value.title()}")
            st.write(f"**Messages:** {len(conversation.messages)}")
            
            # Support tickets
            tickets = st.session_state.chatbot.get_support_tickets(conversation.customer_id)
            if tickets:
                st.subheader("Support Tickets")
                for ticket in tickets:
                    with st.expander(f"Ticket {ticket.id[:8]}..."):
                        st.write(f"**Priority:** {ticket.priority}")
                        st.write(f"**Category:** {ticket.category}")
                        st.write(f"**Status:** {ticket.status}")
                        st.write(f"**Created:** {ticket.created_at.strftime('%Y-%m-%d %H:%M')}")
                        if ticket.description:
                            st.write(f"**Description:** {ticket.description}")
        
        # Quick actions
        st.header("Quick Actions")
        
        if st.button("📊 View Analytics"):
            if st.session_state.conversation_id:
                analytics = st.session_state.chatbot.get_conversation_analytics(st.session_state.conversation_id)
                st.json(analytics)
        
        if st.button("📋 Export Chat"):
            if st.session_state.conversation_history:
                chat_text = "\n\n".join([
                    f"{msg.role.value.upper()}: {msg.content}" 
                    for msg in st.session_state.conversation_history
                ])
                st.download_button(
                    label="Download Chat History",
                    data=chat_text,
                    file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )

if __name__ == "__main__":
    main()
