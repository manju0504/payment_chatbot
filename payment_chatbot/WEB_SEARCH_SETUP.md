# Web Search Setup Guide

## Overview

The chatbot automatically uses **web search for general knowledge queries** that are outside the payment domain. This allows it to answer questions like:

- "Who is the prime minister of India?"
- "What is blockchain?"
- "How does encryption work?"
- "When was Bitcoin invented?"
- "What is the capital of France?"

## 🔍 Search Providers

### 1. **DuckDuckGo (Default - No Setup Required)** ✅

**Status:** Always enabled, works out of the box

The system uses DuckDuckGo as the default search engine. **No API keys or configuration needed!**

**Advantages:**
- ✅ No API keys required
- ✅ No cost
- ✅ Privacy-focused
- ✅ Works immediately
- ✅ No rate limits (reasonable use)

**Usage:**
Simply ask general knowledge questions and they will automatically use DuckDuckGo search.

### 2. **Google Custom Search (Optional - Better Quality)**

**Status:** Optional, requires API keys

For higher quality search results, you can optionally configure Google Custom Search Engine.

**Advantages:**
- ✅ Higher quality results
- ✅ More accurate
- ✅ Better ranking
- ✅ More comprehensive

**Disadvantages:**
- ❌ Requires API keys
- ❌ Limited free quota (100 queries/day)
- ❌ Setup required

---

## 🚀 Quick Test (No Setup Required)

The web search works immediately with DuckDuckGo:

```bash
# Start the server
python -m uvicorn main:app --reload

# Test with general knowledge query
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "role": "general",
    "message": "Who is the prime minister of India?",
    "user_id": "test_user"
  }'
```

**Expected:** The system will use DuckDuckGo to search for the answer!

---

## 🔧 Optional: Setup Google Custom Search

If you want higher quality results, follow these steps:

### Step 1: Get Google API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable **Custom Search API**:
   - Go to "APIs & Services" > "Library"
   - Search for "Custom Search API"
   - Click "Enable"
4. Create credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "API Key"
   - Copy your API key

### Step 2: Create Custom Search Engine

1. Go to [Google Programmable Search Engine](https://programmablesearchengine.google.com/)
2. Click "Add" to create a new search engine
3. Configure:
   - **Sites to search:** Leave empty or enter `*` (search entire web)
   - **Name:** Payment Chatbot Search
   - **Language:** English
4. Click "Create"
5. Copy your **Search Engine ID** (cx parameter)

### Step 3: Configure Environment Variables

Add to your `.env` file:

```bash
# Google Custom Search (Optional)
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_CSE_ID=your_custom_search_engine_id_here
```

### Step 4: Restart Application

```bash
# Restart the server
python -m uvicorn main:app --reload
```

Now Google Search will be used automatically when available!

---

## 🧪 Testing Web Search

### Test 1: General Knowledge (Auto Web Search)

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "role": "general",
    "message": "What is UPI payment system?",
    "user_id": "test"
  }'
```

**Expected:** Uses web search for general UPI information

### Test 2: Domain-Specific (Uses Documents)

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "role": "product_lead",
    "message": "What is our UPI success rate?",
    "user_id": "test"
  }'
```

**Expected:** Uses uploaded documents (not web search)

### Test 3: Mixed Query (Hybrid)

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "role": "general",
    "message": "How does our bank integration compare to industry standards?",
    "user_id": "test"
  }'
```

**Expected:** Uses both documents and web search

---

## 📊 How It Works

### Automatic Detection

The system automatically detects when to use web search:

```python
# General knowledge patterns
if query matches:
  - "who is", "what is", "when was", "how does"
  - "prime minister", "president", "capital of"
  - "define", "meaning of", "explain"
  - No payment-related keywords
  
→ Use Web Search

# Payment-specific queries
if query contains:
  - "transaction", "payment", "UPI", "bank"
  - "success rate", "API", "integration"
  - "compliance", "KYC", "SLA"
  
→ Use Documents First
```

### Search Strategy

```
1. Detect Query Type
   │
   ├─ General Knowledge? → Web Search (Google or DDG)
   │
   ├─ Payment-Specific? → Document Search (Vector/BM25)
   │
   └─ Mixed? → Documents + Web Augmentation
```

### Priority Order

1. **Google CSE** (if configured) - highest quality
2. **DuckDuckGo** (fallback) - always available
3. **Wikipedia** (for factual queries) - additional context

---

## 📝 Example Queries

### Queries That Use Web Search:

✅ "Who is the prime minister of India?"
✅ "What is blockchain technology?"
✅ "When was Bitcoin invented?"
✅ "How does encryption work?"
✅ "What is the capital of France?"
✅ "Define artificial intelligence"
✅ "History of the internet"
✅ "Latest news about cryptocurrency"

### Queries That Use Documents:

✅ "What's our UPI success rate?"
✅ "Show me API integration failures"
✅ "Any compliance issues?"
✅ "HDFC Bank SLA performance"
✅ "Transaction volume this month"
✅ "High-risk accounts detected"

### Queries That Use Both:

✅ "How does our payment processing compare to industry?"
✅ "What is NPCI and what's our UPI volume?"
✅ "Explain KYC and show our compliance rate"

---

## ⚙️ Configuration Options

### Environment Variables (.env)

```bash
# Web Search Configuration

# Google Custom Search (Optional)
GOOGLE_API_KEY=your_api_key
GOOGLE_CSE_ID=your_cse_id

# Search Behavior
MAX_WEB_RESULTS=6           # Number of web results
WEB_SEARCH_TIMEOUT=10       # Timeout in seconds
USE_WIKIPEDIA=true          # Include Wikipedia snippets
```

### Code Configuration (services/web_search.py)

You can customize the search behavior:

```python
# Adjust max results
web_search(query, max_results=10)

# Force specific provider
_google_cse(query)  # Use Google
_ddg(query)         # Use DuckDuckGo
_wikipedia_snippet(query)  # Use Wikipedia
```

---

## 🔍 Search Quality Comparison

| Feature | DuckDuckGo | Google CSE |
|---------|------------|------------|
| Setup Required | ❌ No | ✅ Yes |
| API Key | ❌ Not needed | ✅ Required |
| Cost | ✅ Free | ⚠️ 100 queries/day free |
| Result Quality | ⭐⭐⭐ Good | ⭐⭐⭐⭐⭐ Excellent |
| Privacy | ⭐⭐⭐⭐⭐ Best | ⭐⭐⭐ Standard |
| Speed | ⭐⭐⭐⭐ Fast | ⭐⭐⭐⭐ Fast |
| Reliability | ⭐⭐⭐⭐ High | ⭐⭐⭐⭐⭐ Very High |

---

## 🐛 Troubleshooting

### Issue: Web search not working

**Check:**
```bash
# Test DuckDuckGo
python -c "from duckduckgo_search import DDGS; print(list(DDGS().text('test', max_results=1)))"
```

**Solution:** Ensure `duckduckgo_search` is installed
```bash
pip install duckduckgo_search
```

### Issue: Google search not being used

**Check:**
1. Are environment variables set?
   ```bash
   echo $GOOGLE_API_KEY
   echo $GOOGLE_CSE_ID
   ```

2. Check logs for errors:
   ```bash
   # Should see: "Google CSE returned X results"
   # If not: "Google CSE credentials not found, skipping Google search"
   ```

### Issue: "Too many requests" error

**Solution:** You've exceeded Google's free quota (100/day)
- Wait 24 hours, or
- Upgrade to paid tier, or
- System will automatically fallback to DuckDuckGo

### Issue: No results returned

**Check:**
1. Internet connection
2. Query is appropriate for web search
3. Check logs for errors

---

## 📊 Monitoring

### Check Web Search Usage

View logs to see when web search is triggered:

```bash
# Start with verbose logging
LOG_LEVEL=INFO python -m uvicorn main:app --reload

# Watch for:
INFO:services.web_search:Web search triggered for: Who is...
INFO:services.web_search:Using DuckDuckGo for web search
INFO:services.web_search:DuckDuckGo returned 6 results
```

### Performance Metrics

- DuckDuckGo: ~500-1500ms per query
- Google CSE: ~300-800ms per query
- Wikipedia: ~200-600ms per query

---

## 💡 Best Practices

1. **Use DuckDuckGo for Development**
   - No setup required
   - Good enough for testing
   - No quota limits

2. **Use Google CSE for Production**
   - Better quality results
   - More accurate
   - Worth the setup for user-facing apps

3. **Monitor Usage**
   - Track web search frequency
   - Watch for quota limits
   - Log search quality

4. **Fallback Strategy**
   - Always have DuckDuckGo as fallback
   - Handle API errors gracefully
   - Cache frequent queries

---

## 🎯 Summary

✅ **Web search works out of the box** with DuckDuckGo (no setup!)

✅ **Automatically detects** general knowledge queries

✅ **Optional Google Search** for better quality (requires API keys)

✅ **Hybrid search** combines documents + web when needed

✅ **Smart routing** ensures payment queries use documents first

---

## 📞 Support

If web search isn't working:
1. Check that `duckduckgo_search` is installed
2. Verify internet connection
3. Check application logs for errors
4. Test with simple query: "What is Python?"

For Google CSE issues:
1. Verify API key is valid
2. Check Custom Search Engine ID
3. Ensure API is enabled in Google Cloud Console
4. Check quota limits (100 free queries/day)

---

**Web Search Status:** ✅ Fully Functional  
**Default Provider:** DuckDuckGo (No Setup Required)  
**Optional Provider:** Google Custom Search  
**Last Updated:** October 2024
