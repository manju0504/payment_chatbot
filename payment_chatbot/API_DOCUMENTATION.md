# API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication

The API uses JWT (JSON Web Token) bearer authentication for protected endpoints.

### Get Access Token

**Endpoint:** `POST /api/auth/login`

**Description:** Authenticate user and receive JWT access token

**Request Body:**
```json
{
  "email": "product_lead@company.com",
  "password": "password123"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user": {
    "user_id": "user_prod_001",
    "email": "product_lead@company.com",
    "role": "product_lead",
    "full_name": "Product Lead"
  }
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid credentials
```json
{
  "detail": "Incorrect email or password"
}
```

**Demo Accounts:**
| Email | Password | Role |
|-------|----------|------|
| product_lead@company.com | password123 | product_lead |
| tech_lead@company.com | password123 | tech_lead |
| compliance@company.com | password123 | compliance_lead |
| bank_alliance@company.com | password123 | bank_alliance_lead |
| demo@company.com | demo123 | general |

---

### Get Current User

**Endpoint:** `GET /api/auth/me`

**Description:** Get authenticated user information

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:** `200 OK`
```json
{
  "user_id": "user_prod_001",
  "email": "product_lead@company.com",
  "role": "product_lead",
  "full_name": "Product Lead"
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid or expired token

---

## Chat Endpoints

### Send Query

**Endpoint:** `POST /api/chat`

**Description:** Send a query to the chatbot with stakeholder-specific processing

**Headers:**
```
Content-Type: application/json
X-User-Id: user123  (optional, for tracking)
```

**Request Body:**
```json
{
  "role": "product_lead",
  "message": "What's the success rate of UPI transactions?",
  "user_id": "user123",
  "restrict_doc_ids": []
}
```

**Parameters:**
- `role` (string, required): Stakeholder role
  - Values: `product_lead`, `tech_lead`, `compliance_lead`, `bank_alliance_lead`, `general`
- `message` (string, required): User query
- `user_id` (string, optional): User identifier for history tracking
- `restrict_doc_ids` (array, optional): Filter search to specific documents

**Response:** `200 OK`
```json
{
  "answer": "[Product Lead View] The UPI transaction success rate is 97.75% based on the October 2024 report, with 14,891 successful transactions out of 15,234 total transactions.",
  "role": "product_lead",
  "role_name": "Product Lead",
  "citations": [
    "doc:upi_transaction_report.txt"
  ],
  "confidence": 0.87,
  "recommendations": [
    "Consider analyzing trends over time for better insights"
  ],
  "response_style": "business-focused with metrics and trends",
  "latency_ms": 850,
  "query_intent": {
    "query_type": "quantitative",
    "entities": {
      "has_time_reference": true,
      "has_metric": true,
      "has_comparison": false
    },
    "matched_keywords": ["transaction", "success", "rate"],
    "focus_areas": ["metrics", "conversion", "success_rate", "user_behavior", "product_performance"],
    "role_name": "Product Lead"
  }
}
```

**Error Responses:**
- `400 Bad Request`: Empty message
```json
{
  "detail": "Empty message"
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -H "X-User-Id: user123" \
  -d '{
    "role": "product_lead",
    "message": "What is the success rate?",
    "user_id": "user123"
  }'
```

---

## Document Management

### Upload Document

**Endpoint:** `POST /api/upload`

**Description:** Upload and process a document for semantic search

**Headers:**
```
Content-Type: multipart/form-data
```

**Form Data:**
- `file` (file, required): Document file
  - Supported formats: PDF, DOCX, TXT, MD, CSV
  - Max size: Configured in server (default: reasonable size)
- `user_id` (string, required): User identifier

**Response:** `200 OK`
```json
{
  "ok": true,
  "doc_id": "1696234567-abcd1234",
  "filename": "upi_transaction_report.pdf",
  "doc_type": ".pdf",
  "chunks": 15,
  "chars_indexed": 12450,
  "has_embeddings": true,
  "created_ts": 1696234567
}
```

**Error Responses:**
- `400 Bad Request`: No file provided or invalid format
```json
{
  "ok": false,
  "detail": "No file provided"
}
```

- `500 Internal Server Error`: Processing error
```json
{
  "ok": false,
  "detail": "Error processing document: <error_message>"
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@sample_documents/upi_transaction_report.txt" \
  -F "user_id=user123"
```

**Python Example:**
```python
import requests

url = "http://localhost:8000/api/upload"
files = {"file": open("report.pdf", "rb")}
data = {"user_id": "user123"}

response = requests.post(url, files=files, data=data)
print(response.json())
```

---

## System Endpoints

### Health Check

**Endpoint:** `GET /api/health`

**Description:** Check system health and get supported file types

**Response:** `200 OK`
```json
{
  "status": "ok",
  "accepted_exts": [".pdf", ".docx", ".txt", ".md", ".csv"],
  "version": "1.0.0"
}
```

**cURL Example:**
```bash
curl http://localhost:8000/api/health
```

---

## Response Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Invalid or missing authentication |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error |

---

## Rate Limiting

**Default Limits:**
- 100 requests per minute per user
- 1000 requests per hour per user

**Rate Limit Headers:**
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1696234567
```

**Rate Limit Response:** `429 Too Many Requests`
```json
{
  "detail": "Rate limit exceeded. Please try again later."
}
```

---

## Stakeholder Roles

### Role Definitions

| Role | Focus Areas | Keywords |
|------|-------------|----------|
| **product_lead** | Metrics, conversion, user behavior | transaction, success, rate, volume, trend, popular, method, region |
| **tech_lead** | Technical issues, performance | api, integration, error, failure, latency, performance, system, log |
| **compliance_lead** | Regulatory, risk, audit | kyc, aml, compliance, regulation, audit, risk, suspicious |
| **bank_alliance_lead** | Partnership, SLA | sla, partner, bank, integration, health, agreement, violation |
| **general** | General information | - |

### Role-Specific Response Formatting

Each role receives responses tailored to their perspective:

**Product Lead:**
- Focus on business metrics and trends
- High-level strategic information
- Quantitative data emphasis

**Tech Lead:**
- Technical details with error codes
- Performance metrics and latency
- System health indicators

**Compliance Lead:**
- Risk assessment and regulatory status
- Detailed citations for audit
- Compliance score emphasis

**Bank Alliance Lead:**
- SLA metrics and partnership health
- Contract status and violations
- Financial performance data

---

## Error Handling

### Standard Error Response Format

```json
{
  "detail": "Error message describing what went wrong",
  "error_code": "SPECIFIC_ERROR_CODE",
  "timestamp": "2024-10-02T10:30:00Z"
}
```

### Common Error Codes

| Code | Description | Solution |
|------|-------------|----------|
| `INVALID_ROLE` | Unknown stakeholder role | Use valid role from list |
| `DOCUMENT_NOT_FOUND` | Document ID not found | Check document ID or upload document |
| `EMPTY_QUERY` | Query message is empty | Provide non-empty message |
| `PROCESSING_ERROR` | Document processing failed | Check document format and content |
| `AUTH_REQUIRED` | Authentication required | Provide valid JWT token |
| `TOKEN_EXPIRED` | JWT token expired | Re-authenticate to get new token |

---

## Webhooks (Future Feature)

**Coming Soon:** Webhook support for real-time notifications

- Document processing completion
- High-confidence answers
- Suspicious activity alerts

---

## SDK Examples

### Python

```python
import requests

class PaymentChatbot:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.token = None
    
    def login(self, email, password):
        response = requests.post(
            f"{self.base_url}/api/auth/login",
            json={"email": email, "password": password}
        )
        data = response.json()
        self.token = data["access_token"]
        return data
    
    def query(self, message, role="general", user_id="user123"):
        headers = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        
        response = requests.post(
            f"{self.base_url}/api/chat",
            headers=headers,
            json={
                "role": role,
                "message": message,
                "user_id": user_id
            }
        )
        return response.json()
    
    def upload_document(self, file_path, user_id="user123"):
        with open(file_path, "rb") as f:
            response = requests.post(
                f"{self.base_url}/api/upload",
                files={"file": f},
                data={"user_id": user_id}
            )
        return response.json()

# Usage
chatbot = PaymentChatbot()
chatbot.login("product_lead@company.com", "password123")

# Upload document
result = chatbot.upload_document("report.pdf")
print(f"Uploaded: {result['doc_id']}")

# Query
answer = chatbot.query("What's the success rate?", role="product_lead")
print(f"Answer: {answer['answer']}")
print(f"Confidence: {answer['confidence']}")
```

### JavaScript

```javascript
class PaymentChatbot {
  constructor(baseUrl = 'http://localhost:8000') {
    this.baseUrl = baseUrl;
    this.token = null;
  }

  async login(email, password) {
    const response = await fetch(`${this.baseUrl}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    const data = await response.json();
    this.token = data.access_token;
    return data;
  }

  async query(message, role = 'general', userId = 'user123') {
    const headers = { 'Content-Type': 'application/json' };
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    const response = await fetch(`${this.baseUrl}/api/chat`, {
      method: 'POST',
      headers,
      body: JSON.stringify({ role, message, user_id: userId })
    });
    return response.json();
  }

  async uploadDocument(file, userId = 'user123') {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('user_id', userId);

    const response = await fetch(`${this.baseUrl}/api/upload`, {
      method: 'POST',
      body: formData
    });
    return response.json();
  }
}

// Usage
const chatbot = new PaymentChatbot();
await chatbot.login('product_lead@company.com', 'password123');

const answer = await chatbot.query('What is the success rate?', 'product_lead');
console.log(`Answer: ${answer.answer}`);
console.log(`Confidence: ${answer.confidence}`);
```

---

## Interactive API Documentation

For interactive API testing, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Support

For issues or questions:
1. Check the interactive API docs at `/docs`
2. Review the `README.md` for comprehensive guide
3. See `IMPLEMENTATION_GUIDE.md` for technical details
4. Check `TEST_CASES.md` for example queries

---

**API Version:** 1.0.0  
**Last Updated:** October 2024
