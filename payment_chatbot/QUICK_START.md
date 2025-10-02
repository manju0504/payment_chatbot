# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies (2 minutes)

```bash
# Clone or navigate to the project directory
cd payment_chatbot

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Start the Server (1 minute)

```bash
# Start FastAPI server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     🚀 Payment Chatbot starting up...
INFO:     📚 Loading transformer models (this may take a minute)...
INFO:     ✅ Models loaded successfully
INFO:     ✨ Application ready!
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 3: Open the Application (30 seconds)

**Option A: Web Interface**
- Open browser: http://localhost:8000
- You'll see the chat interface automatically

**Option B: API Documentation**
- Open browser: http://localhost:8000/docs
- Interactive API documentation (Swagger UI)

### Step 4: Test the Chatbot (1 minute)

#### Try Without Login (Demo Mode)
1. **Select a role**: Product Lead
2. **Upload a document**: Use `sample_documents/upi_transaction_report.txt`
3. **Ask a question**: "What's the UPI success rate?"
4. **See the response** with citations and confidence score

#### Try With Authentication
1. **Get credentials** (demo users):
   ```
   Email: product_lead@company.com
   Password: password123
   ```

2. **Login via API** (using curl or Postman):
   ```bash
   curl -X POST http://localhost:8000/api/auth/login \
     -H "Content-Type: application/json" \
     -d '{"email":"product_lead@company.com","password":"password123"}'
   ```

3. **Get your token**:
   ```json
   {
     "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
     "token_type": "bearer"
   }
   ```

4. **Use token in requests**:
   ```bash
   curl -X POST http://localhost:8000/api/chat \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{
       "role": "product_lead",
       "message": "What is the success rate?",
       "user_id": "user123"
     }'
   ```

## 📝 Sample Queries by Role

### Product Lead
```
"What's the success rate of UPI transactions?"
"Which payment methods are most popular?"
"Show me transaction volume by region"
"What's the average transaction amount?"
```

### Tech Lead
```
"Are there any API integration failures?"
"What's the average response time for bank APIs?"
"Show me error patterns"
"Which bank has the best uptime?"
```

### Compliance Lead
```
"Any suspicious transaction patterns detected?"
"What's our KYC compliance rate?"
"Show me high-risk accounts"
"How many accounts were reported to authorities?"
```

### Bank Alliance Lead
```
"How is HDFC Bank's SLA performance?"
"Any partnership agreement violations?"
"Which partner has the best health score?"
"Show me upcoming contract renewals"
```

## 📄 Sample Documents Provided

We've included 4 sample documents in `sample_documents/`:

1. **upi_transaction_report.txt**
   - UPI transaction metrics
   - Regional breakdown
   - Payment method popularity

2. **bank_api_integration_report.txt**
   - API performance metrics
   - Error patterns
   - Integration health scores

3. **compliance_audit_report.txt**
   - KYC/AML compliance
   - Suspicious activity monitoring
   - Regulatory status

4. **partnership_sla_report.txt**
   - Bank partnership metrics
   - SLA violations
   - Financial performance

## 🎯 Common Tasks

### Upload a Document

**Via Web UI:**
1. Click "Upload Document" button
2. Select file (PDF, DOCX, TXT, MD, CSV)
3. Click "Upload & Process"
4. Wait for processing confirmation

**Via API:**
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@sample_documents/upi_transaction_report.txt" \
  -F "user_id=user123"
```

### Ask a Question

**Via Web UI:**
1. Select your role from dropdown
2. Type your question in the text box
3. Click "Send" or press Enter
4. View response with confidence score and citations

**Via API:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "role": "product_lead",
    "message": "What is the success rate?",
    "user_id": "user123"
  }'
```

### Check System Health

```bash
curl http://localhost:8000/api/health
```

Expected response:
```json
{
  "status": "ok",
  "accepted_exts": [".pdf", ".docx", ".txt", ".md", ".csv"],
  "version": "1.0.0"
}
```

## 🔐 Demo User Accounts

| Role | Email | Password | Use Case |
|------|-------|----------|----------|
| Product Lead | product_lead@company.com | password123 | Business metrics |
| Tech Lead | tech_lead@company.com | password123 | Technical issues |
| Compliance Lead | compliance@company.com | password123 | Risk & compliance |
| Bank Alliance Lead | bank_alliance@company.com | password123 | Partnership SLAs |
| General | demo@company.com | demo123 | General queries |

## ⚡ Quick Tips

1. **First query slow?** - Models load on first use (~10-30 seconds)
2. **No results?** - Upload relevant documents first
3. **Low confidence?** - Upload more comprehensive documents
4. **Need better answers?** - Try rephrasing your question
5. **Web augmentation** - System automatically searches web for general queries

## 🐛 Troubleshooting

### Issue: Models not loading
**Solution**: Check internet connection, models download from HuggingFace on first run

### Issue: Port 8000 already in use
**Solution**: Change port: `uvicorn main:app --port 8001`

### Issue: Import errors
**Solution**: Make sure all dependencies installed: `pip install -r requirements.txt`

### Issue: Slow responses
**Solution**: First query is slow (model loading). Subsequent queries are faster.

### Issue: No documents found
**Solution**: Upload documents via the UI or API first

## 📚 Next Steps

1. **Read Full Documentation**: See `README.md` for comprehensive guide
2. **API Reference**: Visit http://localhost:8000/docs
3. **Implementation Details**: See `IMPLEMENTATION_GUIDE.md`
4. **Test Cases**: See `TEST_CASES.md` for testing scenarios
5. **Deploy**: See `Dockerfile` and `docker-compose.yml` for deployment

## 🎓 Learn More

- **Architecture**: See architecture diagrams in `IMPLEMENTATION_GUIDE.md`
- **Model Selection**: Learn about model choices in documentation
- **Fine-tuning**: See `document_processor/model_fine_tuning.py`
- **Stakeholder Logic**: See `chatbot/stakeholder_handler.py`

## 💡 Pro Tips

1. **Use specific questions** for better results
2. **Include timeframes** in queries (e.g., "this month", "today")
3. **Role matters** - select the appropriate role for your query type
4. **Upload multiple documents** for comprehensive answers
5. **Check confidence scores** - low scores mean you should add more relevant documents

## 🚀 Production Deployment

For production deployment:

1. **Docker**: 
   ```bash
   docker-compose up -d
   ```

2. **Environment Variables**:
   - Set `SECRET_KEY` to a secure random string
   - Configure proper authentication (not mock users)
   - Set up proper logging and monitoring

3. **Scale**:
   - Use load balancer for multiple instances
   - Consider Redis for caching
   - Use PostgreSQL for user management

---

**Ready to explore?** Start the server and open http://localhost:8000 🎉
