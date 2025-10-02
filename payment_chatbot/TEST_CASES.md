# Test Cases and Demo Script

## Test Dataset Overview

This document provides comprehensive test cases for demonstrating all features of the Multi-Stakeholder Payment Document Chatbot.

## Sample Documents (50+ examples)

### Document Type 1: UPI Transaction Logs (15 documents)

**Sample 1: Daily UPI Report**
```
UPI Transaction Report - October 1, 2024

Transaction Summary:
- Total Transactions: 15,234
- Successful: 14,891 (97.75%)
- Failed: 343 (2.25%)
- Total Volume: ₹45,678,900

Top Transactions:
1. TXN_UPI_001234: user123@paytm → merchant456@phonepe, ₹2,500, SUCCESS
2. TXN_UPI_001235: buyer@gpay → seller@paytm, ₹15,000, SUCCESS
3. TXN_UPI_001236: customer@upi → shop@bhim, ₹750, FAILED (Insufficient Balance)

Regional Breakdown:
- Mumbai: 4,567 transactions (30%)
- Delhi: 3,890 transactions (25.5%)
- Bangalore: 3,234 transactions (21.2%)
- Hyderabad: 2,100 transactions (13.8%)
- Other: 1,443 transactions (9.5%)

Popular Payment Methods:
1. PhonePe: 35%
2. Google Pay: 32%
3. Paytm: 22%
4. BHIM: 11%
```

**Sample 2: High-Value Transaction Alert**
```
ALERT: High-Value UPI Transaction Detected

Transaction ID: TXN_UPI_HV_00567
Date: 2024-10-02 14:35:22
From: premium_user@paytm
To: luxury_merchant@gpay
Amount: ₹99,000
Status: SUCCESS
Time: 1.2 seconds

KYC Status: VERIFIED
AML Check: PASSED
Risk Score: LOW
```

### Document Type 2: Bank API Integration Logs (15 documents)

**Sample 1: API Performance Report**
```
Bank API Integration Report - Week 40, 2024

HDFC Bank Integration (HDFC_INT_001):
- Total API Calls: 45,678
- Success Rate: 99.2%
- Average Response Time: 145ms
- Failures: 365 (Timeout: 200, Auth Error: 100, Server Error: 65)
- Uptime: 99.8%

ICICI Bank Integration (ICICI_INT_002):
- Total API Calls: 38,900
- Success Rate: 98.7%
- Average Response Time: 178ms
- Failures: 506 (Timeout: 350, Network Error: 156)
- Uptime: 99.5%

SBI Integration (SBI_INT_003):
- Total API Calls: 52,100
- Success Rate: 97.8%
- Average Response Time: 210ms
- Failures: 1,146 (Timeout: 800, Server Error: 346)
- Uptime: 98.9%

Critical Errors Today:
- 08:15 AM: ICICI API returned 503 (Resolved in 5 minutes)
- 02:30 PM: HDFC Authentication timeout (Resolved in 2 minutes)
```

**Sample 2: API Error Patterns**
```
Error Analysis Report - October 2024

Top Error Patterns:
1. Timeout Errors (45%):
   - Usually occurs during peak hours (11 AM - 2 PM)
   - Average recovery time: 3 minutes
   - Affected APIs: HDFC, SBI

2. Authentication Failures (25%):
   - Token expiration issues
   - Retry success rate: 95%
   - Recommendation: Implement token refresh

3. Rate Limit Exceeded (20%):
   - Occurs at month-end
   - Need to upgrade API tier

4. Server Errors (10%):
   - Bank-side issues
   - Average resolution: 15 minutes
```

### Document Type 3: Compliance Audit Reports (10 documents)

**Sample 1: KYC Compliance Report**
```
KYC Compliance Audit - Q3 2024

Overall Compliance Score: 96.5%

KYC Verification Status:
- Total Customers: 125,678
- Fully Verified: 121,340 (96.5%)
- Partially Verified: 3,120 (2.5%)
- Pending Verification: 1,218 (1.0%)

High-Risk Accounts Identified: 45
- Suspicious Pattern Detection: 28
- Unusual Transaction Volume: 12
- Multiple Failed Transactions: 5

Actions Taken:
- 28 accounts temporarily suspended
- 15 accounts escalated to fraud team
- 2 accounts reported to regulatory authorities

AML Checks:
- Total Transactions Screened: 1,234,567
- Flagged for Review: 456 (0.037%)
- Confirmed Suspicious: 12 (0.001%)
- Reported to FIU: 3

Audit Trail Completeness: 100%
- All high-value transactions (>₹50,000) have complete audit trails
- Average audit trail retrieval time: 2.3 seconds
```

**Sample 2: Suspicious Transaction Alert**
```
COMPLIANCE ALERT: Suspicious Pattern Detected

Alert ID: COMP_ALT_2024_1023
Date: 2024-10-02
Priority: HIGH

Pattern Identified:
- User ID: user_suspicious_789
- Transaction Count: 47 transactions in 2 hours
- Total Amount: ₹4,75,000
- All transactions to different merchants
- Unusual for this user's profile

Risk Factors:
1. Transaction frequency: 800% above normal
2. Transaction amount: 1200% above average
3. Multiple beneficiaries: 47 unique merchants
4. Geographic spread: 8 different cities

Recommended Actions:
- Temporarily freeze account
- Contact user for verification
- Review transaction details
- Check for account compromise

AML Score: 85/100 (High Risk)
```

### Document Type 4: Partnership SLA Documents (10 documents)

**Sample 1: Bank Partnership SLA Report**
```
Partnership SLA Report - HDFC Bank
Period: October 2024

SLA Metrics:
- API Uptime: 99.8% (Target: 99.5%) ✓
- Response Time: 145ms (Target: <200ms) ✓
- Success Rate: 99.2% (Target: >98%) ✓
- Peak Load Handling: 5,000 TPS (Target: 4,000 TPS) ✓

Integration Health Score: 98/100 (Excellent)

No SLA Violations Detected

Partnership Performance:
- Transaction Volume: 1,250,000
- Revenue Share: ₹12,45,000
- Customer Satisfaction: 4.7/5.0

Upcoming Renewals:
- Contract expires: March 31, 2025
- Renewal discussion scheduled: December 2024
```

**Sample 2: SLA Violation Report**
```
SLA VIOLATION ALERT - Axis Bank Partnership

Violation Details:
- Partner: Axis Bank (AXIS_INT_004)
- Date: October 1, 2024
- Duration: 45 minutes (2:15 PM - 3:00 PM)
- Violation Type: API Downtime

Impact:
- Failed Transactions: 1,234
- Affected Customers: 890
- Revenue Loss: ~₹45,000

Root Cause:
- Bank-side server maintenance (unscheduled)
- No advance notification provided

SLA Terms Breached:
- Uptime Guarantee: 99.5% (Actual: 98.9%)
- Advance Notice: 24 hours (Actual: 0 hours)

Penalties:
- SLA credit: ₹50,000
- Service credit for next month

Action Items:
- Formal complaint filed
- Request for improved communication
- Review partnership terms
```

## Test Queries by Stakeholder

### Product Lead Queries (20+ examples)

#### Quantitative Queries
1. "What's the success rate of UPI transactions this month?"
   - Expected: "97.75% based on October report..."
   - Confidence: >0.85

2. "Which payment methods are most popular?"
   - Expected: "PhonePe (35%), Google Pay (32%), Paytm (22%)..."
   - Confidence: >0.80

3. "Show me transaction volume trends by region"
   - Expected: "Mumbai leads with 30%, followed by Delhi (25.5%)..."
   - Confidence: >0.80

4. "How many transactions failed today?"
   - Expected: "343 transactions failed (2.25%)..."
   - Confidence: >0.75

5. "What's the average transaction amount?"
   - Expected: "Average transaction: ₹3,000 based on total volume..."
   - Confidence: >0.70

#### Behavioral Queries
6. "What time of day has the most transactions?"
   - Expected: "Peak hours are 11 AM - 2 PM..."
   - Confidence: >0.75

7. "Which merchant categories are trending?"
   - Expected: Should provide merchant category analysis if available

8. "Compare transaction volumes: this month vs last month"
   - Expected: Should provide comparison if historical data available

### Tech Lead Queries (20+ examples)

#### Performance Queries
1. "Are there any API integration failures today?"
   - Expected: "Yes, ICICI API had 503 error at 08:15 AM..."
   - Confidence: >0.85

2. "What's the average response time for bank APIs?"
   - Expected: "HDFC: 145ms, ICICI: 178ms, SBI: 210ms..."
   - Confidence: >0.85

3. "Show me error patterns in payment processing"
   - Expected: "45% timeout errors, 25% auth failures..."
   - Confidence: >0.80

4. "Which bank integration has the best uptime?"
   - Expected: "HDFC Bank: 99.8% uptime..."
   - Confidence: >0.85

5. "What are the top 3 error types?"
   - Expected: "1. Timeout (45%), 2. Auth (25%), 3. Rate Limit (20%)..."
   - Confidence: >0.80

#### Technical Analysis
6. "Why are we seeing authentication timeouts with HDFC?"
   - Expected: "Token expiration issues during peak hours..."
   - Confidence: >0.70

7. "What's the retry success rate for failed transactions?"
   - Expected: "95% for authentication failures..."
   - Confidence: >0.75

8. "Show me API response time distribution"
   - Expected: Should provide response time breakdown

### Compliance Lead Queries (15+ examples)

#### Risk Assessment
1. "Any suspicious transaction patterns detected?"
   - Expected: "Yes, user_suspicious_789 showed unusual patterns..."
   - Confidence: >0.85

2. "Are we meeting KYC requirements?"
   - Expected: "96.5% compliance rate, 121,340 fully verified..."
   - Confidence: >0.85

3. "Show me audit trail for high-value transactions"
   - Expected: "100% completeness for transactions >₹50,000..."
   - Confidence: >0.80

4. "How many high-risk accounts do we have?"
   - Expected: "45 high-risk accounts identified..."
   - Confidence: >0.85

5. "What's our AML compliance score?"
   - Expected: "456 flagged (0.037%), 12 confirmed suspicious..."
   - Confidence: >0.80

#### Regulatory Queries
6. "How many accounts were reported to authorities?"
   - Expected: "3 accounts reported to FIU..."
   - Confidence: >0.85

7. "Show me recent compliance violations"
   - Expected: Should list any violations found

8. "What's the average time to complete KYC verification?"
   - Expected: Should provide KYC completion time if available

### Bank Alliance Lead Queries (15+ examples)

#### SLA Performance
1. "How is our SLA performance with HDFC Bank?"
   - Expected: "99.8% uptime, 145ms response time, no violations..."
   - Confidence: >0.85

2. "What's the integration health score for HDFC partnership?"
   - Expected: "98/100 (Excellent) based on SLA metrics..."
   - Confidence: >0.85

3. "Any partnership agreement violations?"
   - Expected: "Yes, Axis Bank violated uptime SLA on Oct 1..."
   - Confidence: >0.85

4. "Which bank partner has the best performance?"
   - Expected: "HDFC Bank: 99.8% uptime, fastest response time..."
   - Confidence: >0.80

5. "Show me upcoming contract renewals"
   - Expected: "HDFC contract expires March 31, 2025..."
   - Confidence: >0.75

#### Partnership Analysis
6. "What was the revenue from HDFC partnership this month?"
   - Expected: "₹12,45,000 revenue share..."
   - Confidence: >0.80

7. "Calculate SLA credits for Axis Bank violation"
   - Expected: "₹50,000 SLA credit + service credit..."
   - Confidence: >0.80

8. "Which partner handles the most transaction volume?"
   - Expected: Should provide partner transaction comparison

## Expected Accuracy Metrics

### Success Criteria
- **Overall Accuracy**: >85% relevant responses ✓
- **Response Time**: <3 seconds for typical queries ✓
- **Document Processing**: Support multiple formats ✓
- **Concurrent Users**: Rate limiting enabled ✓

### Per-Role Accuracy Targets
- **Product Lead**: >85% (focus on metrics, trends)
- **Tech Lead**: >90% (technical details, error codes)
- **Compliance Lead**: >90% (risk factors, regulations)
- **Bank Alliance Lead**: >85% (SLA metrics, partnerships)

## Edge Cases and Error Handling

### Edge Case 1: Empty Documents
**Input**: Upload empty PDF
**Expected**: Error message "Document has no extractable text"

### Edge Case 2: Query with No Matches
**Input**: "What's the weather today?"
**Expected**: Web search fallback or "Please upload relevant documents"

### Edge Case 3: Ambiguous Role Query
**Input**: Product Lead asks technical question
**Expected**: Still answers but may suggest Tech Lead perspective

### Edge Case 4: Multiple Document Types
**Input**: Query spanning multiple document types
**Expected**: Retrieve from all relevant types and synthesize answer

### Edge Case 5: Very Long Documents
**Input**: Upload 500-page PDF
**Expected**: Process successfully with chunking (may take longer)

## Performance Benchmarks

### Upload Performance
- PDF (10 pages): ~2-3 seconds
- DOCX (5 pages): ~1-2 seconds
- CSV (1000 rows): ~3-4 seconds
- Large PDF (100 pages): ~15-20 seconds

### Query Performance
- Simple query (BM25): 100-300ms
- Semantic search (Vector): 200-500ms
- QA inference (RoBERTa): 500-1000ms
- Total with web search: 1500-2500ms

### Concurrent Users
- 10 users: <3s response time
- 50 users: <5s response time (with rate limiting)
- 100 users: May need horizontal scaling

## Demo Script

### Part 1: Setup (5 minutes)
1. Start application: `uvicorn main:app --reload`
2. Open browser: http://localhost:8000
3. Show API docs: http://localhost:8000/docs
4. Show health check: http://localhost:8000/api/health

### Part 2: Document Upload (5 minutes)
1. Select Product Lead role
2. Upload UPI transaction report
3. Show processing status
4. Upload Bank API integration log
5. Upload Compliance report
6. Show document list

### Part 3: Query Demonstration (10 minutes)

#### Product Lead Scenario
1. Query: "What's the UPI success rate?"
2. Show answer with citations
3. Query: "Which payment method is most popular?"
4. Show role-specific formatting

#### Tech Lead Scenario
1. Switch to Tech Lead role
2. Query: "Are there any API failures?"
3. Show technical details
4. Query: "What's the average API response time?"
5. Show performance metrics

#### Compliance Lead Scenario
1. Switch to Compliance Lead role
2. Query: "Any suspicious patterns detected?"
3. Show risk assessment
4. Query: "What's our KYC compliance rate?"
5. Show regulatory metrics

#### Bank Alliance Lead Scenario
1. Switch to Bank Alliance Lead role
2. Query: "How is HDFC Bank's SLA performance?"
3. Show partnership metrics
4. Query: "Any SLA violations?"
5. Show violation details

### Part 4: Advanced Features (5 minutes)
1. Show confidence scores
2. Demonstrate web search fallback
3. Show query history
4. Demonstrate role-based filtering
5. Show error handling (invalid query)

## Automated Test Suite

```bash
# Run all tests
pytest tests/ -v

# Run specific test categories
pytest tests/test_document_processor.py -v
pytest tests/test_vector_search.py -v
pytest tests/test_stakeholder_handler.py -v
pytest tests/test_api_endpoints.py -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html
```

---

This test suite ensures comprehensive validation of all assignment requirements and demonstrates the chatbot's capabilities across all stakeholder roles.
