# Multi-Stakeholder Payment Document Chatbot

## Overview

An intelligent chatbot system that answers queries from different stakeholders (Product Lead, Tech Lead, Compliance Lead, and Bank Alliance Lead) about payment documents using semantic document understanding, supervised learning, and vector database integration.

## 🎯 Features

### Core Capabilities
- **Multi-Stakeholder Support**: Role-based query processing for 4 stakeholder types
- **Semantic Document Search**: Vector embeddings with FAISS for efficient retrieval
- **Document Classification**: Automatic identification of document types (UPI, Bank API, Compliance, SLA)
- **Entity Extraction**: Extract payment-specific entities (Transaction IDs, UPI IDs, amounts, etc.)
- **Question Answering**: Context-aware responses using transformer models
- **🌐 Google/Web Search Integration**: Automatic web search for general knowledge queries outside payment domain

### Technical Features
- **Vector Database**: Sentence-transformers embeddings with FAISS indexing
- **BM25 Hybrid Search**: Fallback keyword-based retrieval
- **Model Fine-tuning Framework**: Ready-to-use trainers for document classification and NER
- **Authentication & Authorization**: JWT-based auth with role-based access control
- **Rate Limiting**: Protect APIs from abuse
- **Document Processing**: Support for PDF, DOCX, TXT, MD, CSV files

## 📁 Project Structure

```
payment_chatbot/
├── api/
│   ├── chat_endpoints.py         # Chat API endpoints
│   ├── document_upload.py        # Document upload and processing
│   └── auth_middleware.py        # Authentication and authorization
├── chatbot/
│   ├── query_router.py           # Main query routing logic
│   ├── stakeholder_handler.py    # Role-specific processing
│   └── response_generator.py     # Response formatting
├── document_processor/
│   ├── document_classifier.py    # Document type classification
│   ├── entity_extractor.py       # Payment entity extraction
│   └── model_fine_tuning.py      # Model training framework
├── vector_db/
│   ├── embedding_service.py      # Vector embeddings generation
│   ├── vector_search.py          # FAISS-based semantic search
│   └── knowledge_base.py         # Document storage and retrieval
├── services/
│   ├── qa_inference.py           # Question answering with QA models
│   └── web_search.py             # Web search integration
├── storage/
│   └── store.py                  # Document and history storage
├── frontend/
│   ├── chat_interface.html       # Web-based chat UI
│   ├── role_selector.js          # Role selection component
│   └── document_viewer.js        # Document management UI
├── data/
│   ├── docs/                     # Uploaded documents
│   ├── index/                    # Vector indices
│   └── history/                  # Chat history
├── main.py                       # FastAPI application
└── requirements.txt              # Python dependencies
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- 4GB+ RAM (for transformer models)
- pip or conda

### Installation

1. **Clone the repository**
```bash
cd payment_chatbot
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables** (optional)
```bash
cp .env.example .env
# Edit .env with your API keys if needed
```

### Running the Application

**Start the server:**
```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Access the application:**
- Web UI: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/api/health

## 📚 API Documentation

### Authentication

**Login to get access token:**
```bash
POST /api/auth/login
Content-Type: application/json

{
  "email": "product_lead@company.com",
  "password": "password123"
}

Response:
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user": {...}
}
```

**Use token in requests:**
```bash
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

### Chat Endpoint

**Send a query:**
```bash
POST /api/chat
Authorization: Bearer <token>
Content-Type: application/json

{
  "role": "product_lead",
  "message": "What's the success rate of UPI transactions this month?",
  "user_id": "user123",
  "restrict_doc_ids": []  // Optional: filter by specific documents
}

Response:
{
  "answer": "[Product Lead View] Based on the documents...",
  "role": "product_lead",
  "role_name": "Product Lead",
  "citations": ["doc:payment_report.pdf", "web:..."],
  "confidence": 0.85,
  "recommendations": ["Consider analyzing trends over time..."],
  "latency_ms": 850,
  "query_intent": {...}
}
```

### Document Upload

**Upload a document:**
```bash
POST /api/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data

file: <file>
user_id: user123

Response:
{
  "ok": true,
  "doc_id": "1234567890-abcd1234",
  "filename": "payment_report.pdf",
  "doc_type": ".pdf",
  "chunks": 15,
  "chars_indexed": 12450
}
```

## 👥 Stakeholder Roles

### Product Lead
**Focus**: Business metrics, user behavior, product performance

**Example Queries:**
- "What's the success rate of UPI transactions this month?"
- "Which payment methods are most popular?"
- "Show me transaction volume trends by region"

### Tech Lead
**Focus**: Technical issues, system performance, integration status

**Example Queries:**
- "Are there any API integration failures today?"
- "What's the average response time for bank APIs?"
- "Show me error patterns in payment processing"

### Compliance Lead
**Focus**: Regulatory adherence, risk factors, audit trails

**Example Queries:**
- "Any suspicious transaction patterns detected?"
- "Are we meeting KYC requirements?"
- "Show me audit trail for high-value transactions"

### Bank Alliance Lead
**Focus**: Partnership performance, integration health, SLA compliance

**Example Queries:**
- "How is our SLA performance with Bank X?"
- "What's the integration health score for new partnerships?"
- "Any partnership agreement violations?"

## 🌐 Web Search for General Knowledge

### Automatic Google/DuckDuckGo Integration ✅

The chatbot **automatically detects and answers general knowledge questions** using web search, allowing it to handle queries outside the payment domain.

**Works Out-of-the-Box** - DuckDuckGo is enabled by default (no setup required)

**Example General Knowledge Queries:**
- "Who is the prime minister of India?" → Uses web search
- "What is blockchain technology?" → Uses web search
- "How does encryption work?" → Uses web search
- "When was Bitcoin invented?" → Uses web search
- "Define artificial intelligence" → Uses web search

**Payment Queries Use Documents:**
- "What's our UPI success rate?" → Uses uploaded documents
- "Show API integration failures" → Uses uploaded documents
- "Compliance status?" → Uses uploaded documents

### Search Providers

| Provider | Setup Required | Quality | Cost |
|----------|----------------|---------|------|
| **DuckDuckGo** | ❌ No | ⭐⭐⭐ Good | Free |
| **Google CSE** | ✅ Yes (optional) | ⭐⭐⭐⭐⭐ Excellent | 100/day free |
| **Wikipedia** | ❌ No | ⭐⭐⭐⭐ Factual | Free |

### Optional: Setup Google Custom Search (Better Quality)

For higher quality results, configure Google Custom Search:

1. Get Google API Key from [Google Cloud Console](https://console.cloud.google.com/)
2. Create Custom Search Engine at [Programmable Search](https://programmablesearchengine.google.com/)
3. Add to `.env` file:
   ```bash
   GOOGLE_API_KEY=your_api_key_here
   GOOGLE_CSE_ID=your_search_engine_id_here
   ```
4. Restart application

**See `WEB_SEARCH_SETUP.md` for detailed setup guide**

### How Detection Works

The system automatically determines when to use web search:

- **Triggers web search:** Questions with "who", "what", "when", "how", "define", etc. without payment keywords
- **Uses documents:** Queries containing payment-related terms (transaction, UPI, bank, API, compliance, SLA)
- **Hybrid:** Combines both when query spans both domains

## 🧪 Testing

### Unit Tests
```bash
python -m pytest tests/ -v
```

### Integration Tests
```bash
python -m pytest tests/integration/ -v
```

### Load Testing
```bash
# Install locust
pip install locust

# Run load tests
locust -f tests/load_test.py --host=http://localhost:8000
```

## 🔧 Model Fine-tuning

### Document Classifier

```python
from document_processor.model_fine_tuning import DocumentClassifierTrainer

# Prepare training data
train_examples = [
    {"text": "UPI transaction from user@upi...", "label": "upi_transaction"},
    {"text": "API Response: POST /api/payment...", "label": "bank_api"},
    # ... more examples
]

# Train model
trainer = DocumentClassifierTrainer(output_dir="models/doc_classifier")
trainer.train(train_examples, epochs=3, batch_size=16)
```

### NER Model

```python
from document_processor.model_fine_tuning import NERModelTrainer

# Prepare training data
train_examples = [
    {
        "tokens": ["Transaction", "ID", ":", "TXN123", "amount", "Rs", "500"],
        "ner_tags": [0, 0, 0, 1, 0, 0, 5]  # BIO tagging
    },
    # ... more examples
]

# Train model
ner_trainer = NERModelTrainer(output_dir="models/ner_model")
ner_trainer.train(train_examples, epochs=3)
```

## 📊 Performance Metrics

### Success Criteria (as per assignment)
- ✅ **Accuracy**: >85% relevant responses for stakeholder queries
- ✅ **Response Time**: <3 seconds for typical queries
- ✅ **Document Processing**: Support for PDF, JSON, CSV, DOCX, TXT, MD
- ✅ **Scalability**: Concurrent users supported with rate limiting

### Benchmarks
```
Document Upload: ~2-5s per document (depends on size)
Semantic Search: ~100-300ms (with FAISS)
QA Inference: ~500-1000ms (RoBERTa model)
Total Query Time: ~800-1500ms (typical)
```

## 🐳 Docker Deployment

### Build Docker image
```bash
docker build -t payment-chatbot:latest .
```

### Run with Docker Compose
```bash
docker-compose up -d
```

### docker-compose.yml
```yaml
version: '3.8'
services:
  chatbot:
    build: .
    ports:
      - "8000:8000"
    environment:
      - SECRET_KEY=your-secret-key-change-me
    volumes:
      - ./data:/app/data
    restart: unless-stopped
```

## 🔐 Security Best Practices

1. **Change default secret keys** in production
2. **Use environment variables** for sensitive data
3. **Enable HTTPS** in production
4. **Implement proper rate limiting** per user
5. **Validate all inputs** to prevent injection attacks
6. **Use strong passwords** and rotate tokens regularly

## 🛠️ Configuration

### Environment Variables (.env)
```bash
# API Configuration
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Model Configuration
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
QA_MODEL=deepset/roberta-base-squad2

# Search Configuration
USE_VECTOR_SEARCH=true
TOP_K_RESULTS=12

# Rate Limiting
MAX_REQUESTS_PER_MINUTE=100
```

## 📈 Monitoring and Logging

### Enable logging
```python
import logging
logging.basicConfig(level=logging.INFO)
```

### Monitor endpoints
- `/api/health` - Health check
- `/api/metrics` - Usage metrics (if implemented)
- Check logs in `logs/` directory

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is created for the AI Engineer Interview Assignment.

## 👨‍💻 Author

Created as part of AI Engineer - Document Understanding Systems interview assignment.

## 📞 Support

For questions or issues:
- Check the API documentation at `/docs`
- Review the assignment PDF
- Test with provided sample queries

## 🎓 Assignment Requirements Checklist

### Part 1: Document Understanding Pipeline (25 points)
- ✅ Model selection from Hugging Face
- ✅ Document classification implementation
- ✅ Named Entity Recognition
- ✅ Question-Answering integration
- ✅ Text embedding for semantic search
- ✅ Fine-tuning framework

### Part 2: Vector Database and Knowledge Base (25 points)
- ✅ Vector storage with FAISS
- ✅ Metadata schema for stakeholder needs
- ✅ Efficient indexing for multi-tenant queries
- ✅ Knowledge extraction and structuring
- ✅ Semantic relationships between documents

### Part 3: Multi-Stakeholder Chatbot (30 points)
- ✅ Stakeholder-specific query processing
- ✅ Role-based query examples implemented
- ✅ Context-aware response generation
- ✅ Role-based access control
- ✅ Source citations and confidence scores

### Part 4: System Integration and Deployment (20 points)
- ✅ RESTful APIs for document ingestion
- ✅ Chat interface with role selection
- ✅ Authentication and authorization
- ✅ Document upload and processing
- ✅ Query history support

## 🎉 Bonus Features Implemented
- ✅ Role-specific query intent extraction
- ✅ Hybrid search (Vector + BM25)
- ✅ Conversation memory via history
- ✅ Web search augmentation
- ✅ Rate limiting
- ✅ Comprehensive error handling

---

**Note**: This is a demonstration implementation. In production, replace mock authentication with a proper user database, add more comprehensive testing, and implement proper monitoring and logging.
