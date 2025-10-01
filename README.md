# 🤖 Customer Support Chatbot

A sophisticated customer support chatbot built with **LangChain**, **LangGraph**, and **LangSmith** for intelligent conversation routing, knowledge base integration, and human escalation.

## ✨ Features

- **Intelligent Conversation Routing**: Uses LangGraph to route conversations through different states
- **Knowledge Base Integration**: ChromaDB-powered FAQ and knowledge base with semantic search
- **Human Escalation**: Automatic escalation to human agents when needed
- **LangSmith Monitoring**: Full conversation tracing and analytics
- **Web Interface**: Beautiful Streamlit-based chat interface
- **Support Ticket Management**: Automatic ticket creation for escalated conversations
- **Analytics Dashboard**: Real-time conversation and system analytics

## 🏗️ Architecture

The chatbot uses a multi-layered architecture:

1. **LangGraph Workflow**: Handles conversation state management and routing
2. **LangChain Integration**: Powers the core language model interactions
3. **Knowledge Base**: ChromaDB for FAQ and knowledge storage with semantic search
4. **LangSmith Monitoring**: Tracks and analyzes all interactions
5. **Web Interface**: Streamlit for user interaction and management

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key
- LangSmith API key (optional, for monitoring)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd customer-support-chatbot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your API keys:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   LANGSMITH_API_KEY=your_langsmith_api_key_here
   LANGSMITH_PROJECT=customer-support-chatbot
   ```

4. **Run the Streamlit app**
   ```bash
   streamlit run streamlit_app.py
   ```

5. **Access the chatbot**
   Open your browser to `http://localhost:8501`

## 📖 Usage

### Web Interface

The Streamlit app provides a full-featured chat interface with:

- **Chat Interface**: Real-time conversation with the bot
- **Analytics Dashboard**: View conversation and system metrics
- **Knowledge Base Management**: Add/edit FAQs and knowledge items
- **Support Ticket Management**: View and manage escalated tickets

### Programmatic Usage

```python
from chatbot import CustomerSupportChatbot

# Initialize the chatbot
chatbot = CustomerSupportChatbot()

# Start a new conversation
conversation = chatbot.start_conversation(customer_id="user123")

# Process a message
result = chatbot.process_message(conversation.id, "How do I reset my password?")
print(result["response"])

# Check if escalation is needed
if result["needs_human"]:
    print("Conversation escalated to human agent")
```

### Example Scripts

Run the demo:
```bash
python example_usage.py
```

Run interactive chat:
```bash
python example_usage.py --interactive
```

Run test scenarios:
```bash
python test_scenarios.py
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key for GPT models | Yes |
| `LANGSMITH_API_KEY` | LangSmith API key for monitoring | No |
| `LANGSMITH_PROJECT` | LangSmith project name | No |
| `LANGSMITH_ENDPOINT` | LangSmith endpoint URL | No |
| `LANGCHAIN_TRACING_V2` | Enable LangChain tracing | No |
| `LANGCHAIN_DEBUG` | Enable debug mode | No |

### Model Configuration

The chatbot is configured to use:
- **Primary Model**: GPT-4 Turbo Preview
- **Embedding Model**: text-embedding-3-small
- **Temperature**: 0.1 (for consistent responses)

## 🧠 Knowledge Base

### Adding FAQs

```python
faq_id = chatbot.add_faq(
    question="How do I contact support?",
    answer="You can contact us via email, phone, or chat.",
    category="contact",
    keywords=["contact", "support", "help"]
)
```

### Adding Knowledge Items

```python
kb_id = chatbot.add_knowledge_item(
    title="Account Security Guide",
    content="Detailed security best practices...",
    category="security",
    tags=["security", "account", "password"]
)
```

### Searching Knowledge Base

```python
results = chatbot.search_knowledge_base("password reset")
print(results["faq_results"])
print(results["knowledge_results"])
```

## 🔄 LangGraph Workflow

The conversation flow follows this LangGraph structure:

1. **Classify Intent**: Determine message type and intent
2. **Search Knowledge**: Find relevant information in knowledge base
3. **Generate Response**: Create appropriate response using LLM
4. **Check Escalation**: Determine if human intervention is needed
5. **Escalate/Finalize**: Either escalate to human or finalize response

### Escalation Triggers

The chatbot escalates to human agents when:
- User explicitly requests human assistance
- Low confidence in automated response
- No relevant knowledge base results found
- Escalation keywords detected (angry, frustrated, urgent, etc.)

## 📊 Monitoring & Analytics

### LangSmith Integration

When configured, the chatbot logs all interactions to LangSmith for:
- **Conversation Tracing**: Full conversation flow visualization
- **Performance Metrics**: Response times and token usage
- **Error Tracking**: Failed interactions and error analysis
- **Usage Analytics**: Conversation patterns and trends

### Built-in Analytics

The chatbot provides real-time analytics:
- Conversation counts and states
- Average confidence scores
- Knowledge base hit rates
- Escalation rates
- Response times

## 🧪 Testing

### Test Scenarios

The test suite includes scenarios for:
- Basic FAQ interactions
- Escalation requests
- Account and billing issues
- Technical problems
- Edge cases and error handling
- Multi-turn conversations

### Running Tests

```bash
python test_scenarios.py
```

This will generate a detailed test report in `test_report.json`.

## 📁 Project Structure

```
customer-support-chatbot/
├── config.py              # Configuration settings
├── models.py              # Data models and schemas
├── knowledge_base.py      # Knowledge base management
├── langgraph_workflow.py  # LangGraph conversation workflow
├── chatbot.py            # Main chatbot class
├── streamlit_app.py      # Web interface
├── example_usage.py      # Usage examples
├── test_scenarios.py     # Test scenarios
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
├── README.md            # This file
└── data/               # Data storage (created at runtime)
    ├── chroma_db/      # ChromaDB storage
    └── knowledge_base/ # Knowledge base files
```

## 🔒 Security Considerations

- API keys are stored in environment variables
- No sensitive data is logged to LangSmith
- Conversation data is stored locally (configure for production)
- Input validation and sanitization implemented

## 🚀 Deployment

### Local Development

```bash
streamlit run streamlit_app.py
```

### Production Deployment

For production deployment, consider:
- Using a proper database (PostgreSQL, MongoDB)
- Implementing authentication and authorization
- Setting up proper logging and monitoring
- Using environment-specific configurations
- Implementing rate limiting and abuse prevention

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8501

CMD ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the test scenarios for usage examples

## 🔮 Future Enhancements

- Multi-language support
- Voice interface integration
- Advanced analytics dashboard
- Integration with external ticketing systems
- Custom model fine-tuning
- Advanced conversation memory
- Sentiment analysis integration
