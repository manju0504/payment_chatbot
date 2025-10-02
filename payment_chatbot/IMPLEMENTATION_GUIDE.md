# Implementation Guide

## Architecture Overview

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Chat UI      │  │ Role Select  │  │ Doc Upload   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      API Layer (FastAPI)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Auth         │  │ Chat API     │  │ Upload API   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
          ┌─────────────────┴─────────────────┐
          ▼                                   ▼
┌──────────────────────┐          ┌──────────────────────┐
│  Query Router        │          │  Document Processor  │
│  ┌────────────────┐  │          │  ┌────────────────┐  │
│  │ Intent Extract │  │          │  │ Classifier     │  │
│  │ Role Filter    │  │          │  │ NER Extractor  │  │
│  │ Result Rank    │  │          │  │ Chunking       │  │
│  └────────────────┘  │          │  └────────────────┘  │
└──────────────────────┘          └──────────────────────┘
          │                                   │
          ▼                                   ▼
┌──────────────────────┐          ┌──────────────────────┐
│  Vector Database     │          │  Knowledge Base      │
│  ┌────────────────┐  │          │  ┌────────────────┐  │
│  │ FAISS Index    │  │◄─────────┤  │ Doc Storage    │  │
│  │ Embeddings     │  │          │  │ Metadata       │  │
│  └────────────────┘  │          │  └────────────────┘  │
└──────────────────────┘          └──────────────────────┘
          │
          ▼
┌──────────────────────┐
│  QA Service          │
│  ┌────────────────┐  │
│  │ Answer Gen     │  │
│  │ Re-ranker      │  │
│  │ Citation       │  │
│  └────────────────┘  │
└──────────────────────┘
```

## Component Interaction

### 1. Document Upload Flow

```
User → Upload API → Document Processor → Text Extraction
                                              │
                                              ▼
                                        Chunking (800 chars)
                                              │
                                              ▼
                                    Embedding Generation
                                    (sentence-transformers)
                                              │
                                              ▼
                                    Store in Knowledge Base
                                              │
                                              ▼
                                    Build FAISS Index
```

### 2. Query Processing Flow

```
User Query → Chat API → Query Router
                             │
                             ├─→ Extract Intent (stakeholder-specific)
                             │
                             ├─→ Vector Search (FAISS) or BM25
                             │
                             ├─→ Filter by Role (boost relevant docs)
                             │
                             ├─→ Web Search (if needed)
                             │
                             ├─→ QA Model (RoBERTa)
                             │
                             └─→ Format Response (role-specific)
                                      │
                                      ▼
                             Return to User
```

## Model Selection Rationale

### 1. Sentence-Transformers (all-MiniLM-L6-v2)
**Why**: Lightweight (80MB), fast inference (10-20ms), good semantic understanding
**Use Case**: Document and query embeddings for vector search
**Alternatives**: all-mpnet-base-v2 (better quality, slower)

### 2. RoBERTa-base-squad2
**Why**: Pre-trained on SQuAD 2.0, handles unanswerable questions, good extractive QA
**Use Case**: Answer extraction from context
**Alternatives**: BERT-large-squad2 (more accurate, slower)

### 3. DistilBERT-base-uncased
**Why**: Faster than BERT (40% smaller), 97% of BERT performance
**Use Case**: Document classification (fine-tunable)
**Alternatives**: BERT-base-uncased (more accurate)

### 4. BERT-large-cased-conll03
**Why**: Pre-trained on CoNLL-03 NER task, good entity recognition
**Use Case**: Payment entity extraction (Transaction IDs, amounts, etc.)
**Alternatives**: Custom BiLSTM-CRF (requires more training data)

## Vector Database Schema

### Document Metadata Structure

```json
{
  "meta": {
    "doc_id": "1234567890-abcd1234",
    "filename": "payment_report.pdf",
    "doc_type": ".pdf",
    "chars_indexed": 12450,
    "chunks": 15,
    "has_embeddings": true,
    "created_ts": 1696234567,
    "document_class": "upi_transaction",  // Auto-classified
    "entities": {  // Extracted entities
      "transaction_ids": ["TXN123", "TXN456"],
      "amounts": ["500.00", "1250.50"],
      "dates": ["2024-10-01", "2024-10-02"]
    }
  },
  "chunks": [
    {
      "chunk_id": 0,
      "doc_id": "1234567890-abcd1234",
      "source": "payment_report.pdf",
      "text": "UPI Transaction Report for October 2024...",
      "embedding": [0.123, -0.456, ...],  // 384-dim vector
      "entities": {...}  // Chunk-level entities
    }
  ]
}
```

### Vector Index Structure (FAISS)

```python
# Per-user index with metadata
{
  "user_id": "user123",
  "index": faiss.IndexFlatIP,  # Inner product for cosine similarity
  "chunks": [...],  # Chunk metadata
  "dimension": 384,  # Embedding dimension
  "total_docs": 25,
  "total_chunks": 450,
  "last_updated": 1696234567
}
```

## Stakeholder-Specific Query Handling Logic

### Intent Extraction

```python
def extract_query_intent(query: str, role: str):
    # 1. Detect query type
    if "how many" or "what is" in query:
        query_type = "quantitative"
    elif "why" or "explain" in query:
        query_type = "explanatory"
    
    # 2. Extract temporal references
    has_time = "today" or "this month" in query
    
    # 3. Match role keywords
    role_keywords = ROLES[role]["keywords"]
    matched = [kw for kw in role_keywords if kw in query.lower()]
    
    return {
        "query_type": query_type,
        "temporal": has_time,
        "matched_keywords": matched
    }
```

### Role-Based Filtering

```python
def filter_by_role(results: List[Dict], role: str) -> List[Dict]:
    role_keywords = get_role_keywords(role)
    
    for result in results:
        # Boost score if contains role keywords
        keyword_count = sum(1 for kw in role_keywords if kw in result["text"])
        result["score"] += keyword_count * 0.1
        
        # Apply role-specific boosts
        if role == "product_lead":
            if "success rate" in result["text"]:
                result["score"] += 0.2
        elif role == "tech_lead":
            if "error" or "latency" in result["text"]:
                result["score"] += 0.2
    
    return sorted(results, key=lambda x: x["score"], reverse=True)
```

### Response Formatting

```python
def format_for_role(answer: str, role: str, confidence: float):
    role_info = ROLES[role]
    
    # Add role-specific prefix for high confidence
    if confidence > 0.7:
        answer = f"[{role_info['name']} View] {answer}"
    
    # Add recommendations
    recommendations = []
    if role == "product_lead" and confidence > 0.6:
        recommendations.append("Analyze trends over time")
    
    return {
        "answer": answer,
        "role": role,
        "recommendations": recommendations
    }
```

## Search Strategy

### Hybrid Search Approach

1. **Primary**: Vector Search (FAISS)
   - Fast semantic similarity
   - Good for conceptual matches
   - Handles synonyms and paraphrasing

2. **Fallback**: BM25 Keyword Search
   - Exact keyword matching
   - Good for specific terms (IDs, codes)
   - No model dependencies

3. **Web Augmentation**
   - Triggered when:
     - Low document relevance (score < 1.8)
     - General knowledge query
     - Insufficient document context

### Decision Tree

```
Query Received
    │
    ├─ Is General Knowledge? → Web Search
    │
    ├─ Try Vector Search
    │    │
    │    ├─ Good Results (score > 1.8)? → Use Vector Results
    │    └─ Poor Results? → Try BM25
    │
    └─ Insufficient Context? → Add Web Results
```

## Performance Optimization

### 1. Caching Strategy

```python
# Cache vector indices per user
_vector_cache = {
    "user123_all": {
        "index": faiss_index,
        "chunks": [...],
        "created": timestamp
    }
}

# Invalidate on new document upload
def invalidate_cache(user_id):
    keys_to_remove = [k for k in _cache if k.startswith(user_id)]
    for key in keys_to_remove:
        del _cache[key]
```

### 2. Batch Processing

```python
# Generate embeddings in batches
embeddings = encode_text(
    chunk_texts,
    batch_size=32,  # Process 32 chunks at once
    show_progress_bar=False
)
```

### 3. Model Loading

```python
# Load models once at startup
_embedding_model = None

def get_model():
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer('...')
    return _embedding_model
```

## Error Handling

### Graceful Degradation

```python
try:
    # Try vector search
    results = vector_search(user_id, query)
except Exception as e:
    logger.warning(f"Vector search failed: {e}")
    # Fallback to BM25
    results = bm25_search(user_id, query)
```

### Response Quality Checks

```python
if not answer or len(answer) < 10:
    answer = "I couldn't find sufficient information in the documents."
    confidence = 0.3

if confidence < 0.5:
    answer += "\n\nPlease upload relevant documents for better answers."
```

## Security Implementation

### 1. JWT Authentication

```python
# Generate token on login
token = create_access_token(
    data={"sub": user.email, "role": user.role},
    expires_delta=timedelta(minutes=60)
)

# Verify token on each request
payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
```

### 2. Role-Based Access Control

```python
# Decorator for role checking
@app.post("/api/admin/users")
async def list_users(user: Dict = Depends(RoleChecker(["admin"]))):
    # Only admin can access
    return get_all_users()
```

### 3. Rate Limiting

```python
# In-memory rate limiter
rate_limiter = RateLimiter(max_requests=100, window_seconds=60)

# Check before processing
if not rate_limiter.is_allowed(user_id):
    raise HTTPException(429, "Rate limit exceeded")
```

## Testing Strategy

### 1. Unit Tests

```python
def test_document_classification():
    text = "UPI transaction from user@upi amount Rs 500"
    doc_type = classify_text(text)
    assert doc_type == "UPI transaction logs"

def test_entity_extraction():
    text = "Transaction ID: TXN123 amount Rs 500"
    entities = extract_entities(text)
    assert "TXN123" in entities["transaction_id"]
```

### 2. Integration Tests

```python
def test_full_query_flow():
    # Upload document
    response = client.post("/api/upload", files={"file": doc})
    doc_id = response.json()["doc_id"]
    
    # Query document
    response = client.post("/api/chat", json={
        "role": "product_lead",
        "message": "What's the success rate?",
        "restrict_doc_ids": [doc_id]
    })
    
    assert response.status_code == 200
    assert "answer" in response.json()
```

### 3. Performance Tests

```python
def test_response_time():
    start = time.time()
    response = client.post("/api/chat", json={...})
    duration = time.time() - start
    
    assert duration < 3.0  # Must respond within 3 seconds
```

## Deployment Checklist

- [ ] Change SECRET_KEY in production
- [ ] Set up proper user database (not mock)
- [ ] Configure HTTPS
- [ ] Set up proper logging (file rotation)
- [ ] Configure monitoring (Prometheus, Grafana)
- [ ] Set up backup for data/ directory
- [ ] Configure rate limiting per environment
- [ ] Set resource limits (CPU, memory)
- [ ] Test with production-like data volume
- [ ] Set up CI/CD pipeline
- [ ] Configure health checks
- [ ] Set up error alerting

## Scalability Considerations

### Horizontal Scaling
- Stateless API design allows multiple instances
- Shared file storage (S3, NFS) for documents
- Distributed cache (Redis) for vector indices
- Load balancer for request distribution

### Database Migration
- Replace file-based storage with PostgreSQL
- Store embeddings in pgvector extension
- Use separate table for user management

### Model Serving
- Deploy models on separate service
- Use model serving framework (TorchServe, TensorFlow Serving)
- Batch inference for better GPU utilization

---

This implementation guide provides the technical depth required for the assignment while maintaining production readiness.
