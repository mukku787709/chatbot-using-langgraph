"""Knowledge base management for the customer support chatbot."""

import os
import json
from typing import List, Dict, Any, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

from models import FAQ, KnowledgeBaseItem
from config import Config

class KnowledgeBase:
    """Manages the knowledge base for the customer support chatbot."""
    
    def __init__(self):
        """Initialize the knowledge base."""
        self.config = Config()
        self.embeddings_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        
        # Initialize ChromaDB
        os.makedirs(self.config.CHROMA_PERSIST_DIRECTORY, exist_ok=True)
        self.chroma_client = chromadb.PersistentClient(
            path=self.config.CHROMA_PERSIST_DIRECTORY,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Initialize collections
        self.faq_collection = self.chroma_client.get_or_create_collection(
            name="faq",
            metadata={"description": "Frequently Asked Questions"}
        )
        
        self.knowledge_collection = self.chroma_client.get_or_create_collection(
            name="knowledge_base",
            metadata={"description": "General knowledge base"}
        )
        
        # Initialize knowledge base directory
        os.makedirs(self.config.KNOWLEDGE_BASE_DIRECTORY, exist_ok=True)
    
    def add_faq(self, faq: FAQ) -> str:
        """Add a FAQ item to the knowledge base."""
        # Create embedding for the question
        question_embedding = self.embeddings_model.encode(faq.question).tolist()
        
        # Add to ChromaDB
        self.faq_collection.add(
            ids=[faq.id],
            embeddings=[question_embedding],
            documents=[faq.answer],
            metadatas=[{
                "question": faq.question,
                "category": faq.category,
                "keywords": ",".join(faq.keywords),
                "confidence_threshold": faq.confidence_threshold
            }]
        )
        
        # Save to file system
        faq_path = Path(self.config.KNOWLEDGE_BASE_DIRECTORY) / "faq.jsonl"
        with open(faq_path, "a", encoding="utf-8") as f:
            f.write(faq.model_dump_json() + "\n")
        
        return faq.id
    
    def add_knowledge_item(self, item: KnowledgeBaseItem) -> str:
        """Add a knowledge base item."""
        # Split content into chunks
        chunks = self.text_splitter.split_text(item.content)
        
        # Create embeddings for each chunk
        chunk_embeddings = [self.embeddings_model.encode(chunk).tolist() for chunk in chunks]
        
        # Prepare data for ChromaDB
        ids = [f"{item.id}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [{
            "title": item.title,
            "category": item.category,
            "tags": ",".join(item.tags),
            "source": item.source or "",
            "chunk_index": i
        } for i in range(len(chunks))]
        
        # Add to ChromaDB
        self.knowledge_collection.add(
            ids=ids,
            embeddings=chunk_embeddings,
            documents=chunks,
            metadatas=metadatas
        )
        
        # Save to file system
        knowledge_path = Path(self.config.KNOWLEDGE_BASE_DIRECTORY) / "knowledge.jsonl"
        with open(knowledge_path, "a", encoding="utf-8") as f:
            f.write(item.model_dump_json() + "\n")
        
        return item.id
    
    def search_faq(self, query: str, category: Optional[str] = None, limit: int = 5) -> List[Dict[str, Any]]:
        """Search for FAQ items based on query."""
        # Create query embedding
        query_embedding = self.embeddings_model.encode(query).tolist()
        
        # Prepare where clause for category filtering
        where_clause = {}
        if category:
            where_clause["category"] = category
        
        # Search in ChromaDB
        results = self.faq_collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            where=where_clause if where_clause else None
        )
        
        # Format results
        formatted_results = []
        if results['ids'][0]:  # Check if any results found
            for i, doc_id in enumerate(results['ids'][0]):
                formatted_results.append({
                    "id": doc_id,
                    "question": results['metadatas'][0][i]['question'],
                    "answer": results['documents'][0][i],
                    "category": results['metadatas'][0][i]['category'],
                    "distance": results['distances'][0][i],
                    "confidence": 1 - results['distances'][0][i]  # Convert distance to confidence
                })
        
        return formatted_results
    
    def search_knowledge(self, query: str, category: Optional[str] = None, limit: int = 5) -> List[Dict[str, Any]]:
        """Search for knowledge base items based on query."""
        # Create query embedding
        query_embedding = self.embeddings_model.encode(query).tolist()
        
        # Prepare where clause for category filtering
        where_clause = {}
        if category:
            where_clause["category"] = category
        
        # Search in ChromaDB
        results = self.knowledge_collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            where=where_clause if where_clause else None
        )
        
        # Format results
        formatted_results = []
        if results['ids'][0]:  # Check if any results found
            for i, doc_id in enumerate(results['ids'][0]):
                formatted_results.append({
                    "id": doc_id,
                    "title": results['metadatas'][0][i]['title'],
                    "content": results['documents'][0][i],
                    "category": results['metadatas'][0][i]['category'],
                    "tags": results['metadatas'][0][i]['tags'].split(",") if results['metadatas'][0][i]['tags'] else [],
                    "distance": results['distances'][0][i],
                    "confidence": 1 - results['distances'][0][i]  # Convert distance to confidence
                })
        
        return formatted_results
    
    def load_sample_data(self):
        """Load sample FAQ and knowledge base data."""
        sample_faqs = [
            FAQ(
                id="faq_001",
                question="How do I reset my password?",
                answer="To reset your password, go to the login page and click 'Forgot Password'. Enter your email address and follow the instructions sent to your email.",
                category="account",
                keywords=["password", "reset", "forgot", "login"],
                confidence_threshold=0.8
            ),
            FAQ(
                id="faq_002",
                question="What are your business hours?",
                answer="Our customer support is available Monday through Friday from 9 AM to 6 PM EST. We also provide 24/7 automated support through our chatbot.",
                category="hours",
                keywords=["hours", "business", "support", "available", "time"],
                confidence_threshold=0.9
            ),
            FAQ(
                id="faq_003",
                question="How can I cancel my subscription?",
                answer="You can cancel your subscription by logging into your account, going to the 'Billing' section, and clicking 'Cancel Subscription'. You can also contact our support team for assistance.",
                category="billing",
                keywords=["cancel", "subscription", "billing", "unsubscribe"],
                confidence_threshold=0.85
            ),
            FAQ(
                id="faq_004",
                question="How do I update my payment information?",
                answer="To update your payment information, log into your account and navigate to the 'Billing' section. Click on 'Payment Methods' and then 'Update Payment Information'.",
                category="billing",
                keywords=["payment", "update", "billing", "credit card", "payment method"],
                confidence_threshold=0.8
            ),
            FAQ(
                id="faq_005",
                question="What is your refund policy?",
                answer="We offer a 30-day money-back guarantee for all our services. If you're not satisfied, you can request a refund within 30 days of purchase by contacting our support team.",
                category="billing",
                keywords=["refund", "money back", "guarantee", "policy"],
                confidence_threshold=0.9
            )
        ]
        
        sample_knowledge = [
            KnowledgeBaseItem(
                id="kb_001",
                title="Account Security Best Practices",
                content="To keep your account secure, use a strong password with at least 8 characters including uppercase, lowercase, numbers, and special characters. Enable two-factor authentication when available. Never share your login credentials with anyone. Regularly review your account activity and report any suspicious behavior immediately.",
                category="security",
                tags=["security", "password", "authentication", "account"],
                source="Security Team"
            ),
            KnowledgeBaseItem(
                id="kb_002",
                title="Troubleshooting Common Login Issues",
                content="If you're having trouble logging in, first check that your email and password are correct. Clear your browser cache and cookies. Try using a different browser or incognito mode. If the problem persists, use the password reset feature or contact support for assistance.",
                category="technical",
                tags=["login", "troubleshooting", "browser", "cache"],
                source="Technical Support"
            ),
            KnowledgeBaseItem(
                id="kb_003",
                title="Feature Request Process",
                content="We value your feedback! To request a new feature, visit our feedback portal or contact our product team. Please provide detailed information about the feature you'd like to see, including use cases and benefits. We review all requests and prioritize them based on user demand and technical feasibility.",
                category="product",
                tags=["feature", "request", "feedback", "product"],
                source="Product Team"
            )
        ]
        
        # Add sample data
        for faq in sample_faqs:
            self.add_faq(faq)
        
        for knowledge in sample_knowledge:
            self.add_knowledge_item(knowledge)
        
        print("Sample data loaded successfully!")
