# chatbot/query_router.py
from __future__ import annotations
from typing import Optional, List, Dict, Any
from vector_db.knowledge_base import search
from vector_db.vector_search import search as vector_search
from services.web_search import web_search
from services.qa_inference import answer_from_context
from storage.store import save_history
from .stakeholder_handler import (
    extract_query_intent, 
    filter_results_by_role, 
    format_response_for_role,
    normalize_role
)

_SMALL_TALK = {"hi", "hello", "hey", "yo", "hii", "hai", "hola"}

# General-knowledge patterns → prefer web search for these queries
# These queries are outside the payment domain and need web search
_GENERAL_PATTERNS = [
    # People & Organizations
    "who is", "who's", "who are", "prime minister", "president", "ceo of", 
    "founder of", "biography", "born when", "how old is",
    
    # Geography & Demographics
    "capital of", "population of", "country", "city", "located where",
    "how many people", "largest", "smallest",
    
    # Definitions & Concepts
    "what is", "what are", "meaning of", "define", "definition of",
    "explain what", "how does", "how do", "what does",
    
    # Historical Events
    "when was", "when did", "history of", "invented when", "discovered",
    "happened when", "year of",
    
    # Current Events (should use web)
    "latest news", "current", "today's", "recent", "now",
    
    # Science & Technology (general)
    "how to", "why does", "why do", "scientific", "formula",
    
    # Culture & Entertainment
    "movie", "film", "actor", "actress", "singer", "sports", "game"
]

def _looks_general(q: str) -> bool:
    """
    Detect if query is general knowledge (outside payment domain).
    These queries should trigger web search instead of document search.
    
    Examples:
        - "Who is the prime minister of India?" → True
        - "What is blockchain?" → True
        - "What's the UPI success rate?" → False (payment-specific)
    """
    ql = q.lower()
    
    # Check for general knowledge patterns
    if any(p in ql for p in _GENERAL_PATTERNS):
        return True
    
    # Additional heuristic: if query has no payment-related keywords, likely general
    payment_keywords = [
        "transaction", "payment", "upi", "bank", "api", "integration",
        "compliance", "kyc", "aml", "sla", "partner", "merchant",
        "success rate", "failure", "error", "latency", "response time"
    ]
    has_payment_context = any(kw in ql for kw in payment_keywords)
    
    # If no payment context and looks like a question, probably general
    is_question = any(ql.startswith(q) for q in ["what", "who", "when", "where", "why", "how"])
    
    return is_question and not has_payment_context

def route_and_process_query(
    query: str,
    role: str,
    user_id: str,
    restrict_doc_ids: Optional[List[str]] = None,
    use_vector_search: bool = True
) -> Dict[str, Any]:
    """
    Route and process query with stakeholder-specific handling.
    
    Args:
        query: User query
        role: Stakeholder role
        user_id: User identifier
        restrict_doc_ids: Optional document ID filter
        use_vector_search: Whether to use vector search (default: True)
    
    Returns:
        Response dict with answer, citations, confidence, etc.
    """
    q = (query or "").strip()
    role_normalized = normalize_role(role)
    
    if not q:
        return {"role": role_normalized, "answer": "Please enter a question.", "citations": [], "confidence": 0.0}

    if q.lower() in _SMALL_TALK:
        ans = (f"Hi! I'm your {role_normalized.replace('_', ' ').title()} assistant. "
               "Upload payment documents (PDF/DOCX/TXT/MD/CSV) or ask a question. "
               "I'll search your documents first, then add web information if needed.")
        try:
            save_history(user_id, q, ans, [])
        except Exception:
            pass
        return {"role": role_normalized, "answer": ans, "citations": [], "confidence": 0.95}

    # Extract query intent based on role
    intent_info = extract_query_intent(q, role_normalized)
    
    # Step 1: ALWAYS search documents first
    doc_hits: List[Dict[str, Any]] = []
    try:
        if use_vector_search:
            # Try vector search first
            doc_hits = vector_search(user_id, q, top_k=12, restrict_doc_ids=restrict_doc_ids) or []
        else:
            # Fallback to BM25 search
            doc_hits = search(user_id, q, top_k=12, restrict_doc_ids=restrict_doc_ids) or []
    except Exception as e:
        # Fallback to BM25 if vector search fails
        doc_hits = search(user_id, q, top_k=12, restrict_doc_ids=restrict_doc_ids) or []
    
    # Debug logging
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"Query: '{q}' | Found {len(doc_hits)} document chunks")
    
    # Filter and re-rank results by role relevance
    if doc_hits:
        doc_hits = filter_results_by_role(doc_hits, role_normalized, q)
        logger.info(f"After role filtering: {len(doc_hits)} chunks")

    # Step 2: Try to answer from documents first
    answer, citations, confidence = answer_from_context(q, doc_hits, None)
    logger.info(f"Document-only answer confidence: {confidence}")
    
    # Step 3: Use Google search ONLY if:
    # - No documents found, OR
    # - Confidence is low (< 0.5) - LOWERED from 0.6
    need_web = (not doc_hits) or (confidence < 0.5)
    
    if need_web:
        web_hits = web_search(q, max_results=6)
        # Re-generate answer with both doc + web results
        if web_hits:
            answer, citations, confidence = answer_from_context(q, doc_hits, web_hits)

    # Format response for specific role
    response = format_response_for_role(answer, role_normalized, citations, confidence)
    
    # Add query intent info
    response["query_intent"] = intent_info

    try:
        save_history(user_id, q, response["answer"], citations)
    except Exception:
        pass

    return response
