# chatbot/stakeholder_handler.py
# Stakeholder-specific query processing and response generation

from typing import Dict, List, Any, Optional
import re

# Define stakeholder roles and their characteristics
STAKEHOLDER_ROLES = {
    "product_lead": {
        "name": "Product Lead",
        "focus": ["metrics", "conversion", "success_rate", "user_behavior", "product_performance", "trends", "volume", "methods", "regions"],
        "keywords": ["transaction", "upi", "success", "failure", "rate", "volume", "trend", "popular", "method", "region", "user", "behavior"],
        "response_style": "business-focused with metrics and trends",
        "detail_level": "high-level strategic",
    },
    "tech_lead": {
        "name": "Tech Lead",
        "focus": ["technical_issues", "performance", "integration", "errors", "latency", "api", "system_health"],
        "keywords": ["api", "integration", "error", "failure", "latency", "response_time", "performance", "system", "log", "technical", "status_code"],
        "response_style": "technical with specific error codes and performance metrics",
        "detail_level": "technical detailed",
    },
    "compliance_lead": {
        "name": "Compliance Lead",
        "focus": ["regulatory", "risk", "audit", "kyc", "aml", "suspicious_patterns", "compliance"],
        "keywords": ["kyc", "aml", "compliance", "regulation", "audit", "risk", "suspicious", "pattern", "high-value", "violation"],
        "response_style": "compliance-focused with risk assessment",
        "detail_level": "detailed with citations",
    },
    "bank_alliance_lead": {
        "name": "Bank Alliance Lead",
        "focus": ["partnership", "sla", "integration_health", "bank_performance", "agreements"],
        "keywords": ["sla", "partner", "bank", "integration", "health", "agreement", "violation", "performance", "uptime"],
        "response_style": "partnership-focused with SLA metrics",
        "detail_level": "partnership-specific",
    },
    "general": {
        "name": "General User",
        "focus": ["general_information"],
        "keywords": [],
        "response_style": "balanced and comprehensive",
        "detail_level": "moderate",
    }
}

def normalize_role(role: str) -> str:
    """Normalize role string to standard format"""
    r = (role or "").strip().lower().replace(" ", "_")
    
    # Map variations to standard roles
    role_mapping = {
        "product": "product_lead",
        "tech": "tech_lead",
        "engineering": "tech_lead",
        "compliance": "compliance_lead",
        "bank": "bank_alliance_lead",
        "alliance": "bank_alliance_lead",
        "partnership": "bank_alliance_lead",
    }
    
    if r in STAKEHOLDER_ROLES:
        return r
    
    return role_mapping.get(r, "general")

def get_role_info(role: str) -> Dict[str, Any]:
    """Get information about a specific role"""
    normalized_role = normalize_role(role)
    return STAKEHOLDER_ROLES.get(normalized_role, STAKEHOLDER_ROLES["general"])

def role_hint(role: str) -> str:
    """Generate a contextual hint for response generation based on role"""
    role_info = get_role_info(role)
    return f"Provide a {role_info['response_style']} response with {role_info['detail_level']} information."

def extract_query_intent(query: str, role: str) -> Dict[str, Any]:
    """
    Analyze query to extract intent and relevant information based on stakeholder role.
    
    Returns:
        Dict with query_type, entities, and focus_areas
    """
    q_lower = query.lower()
    role_info = get_role_info(role)
    
    # Detect query type
    query_type = "informational"
    if any(word in q_lower for word in ["how many", "what is", "show me", "count"]):
        query_type = "quantitative"
    elif any(word in q_lower for word in ["why", "how", "explain"]):
        query_type = "explanatory"
    elif any(word in q_lower for word in ["list", "show", "display"]):
        query_type = "listing"
    
    # Extract entities
    entities = {
        "has_time_reference": bool(re.search(r'\b(today|yesterday|this month|last week|month|week|day)\b', q_lower)),
        "has_metric": bool(re.search(r'\b(rate|percentage|count|number|volume|trend|average)\b', q_lower)),
        "has_comparison": bool(re.search(r'\b(compare|vs|versus|better|worse|higher|lower)\b', q_lower)),
    }
    
    # Identify matching keywords from role
    matched_keywords = [kw for kw in role_info["keywords"] if kw in q_lower]
    
    return {
        "query_type": query_type,
        "entities": entities,
        "matched_keywords": matched_keywords,
        "focus_areas": role_info["focus"],
        "role_name": role_info["name"]
    }

def filter_results_by_role(results: List[Dict[str, Any]], role: str, query: str) -> List[Dict[str, Any]]:
    """
    Filter and rank search results based on stakeholder role relevance.
    
    Args:
        results: List of search results with text and scores
        role: Stakeholder role
        query: Original query
    
    Returns:
        Filtered and re-ranked results
    """
    role_info = get_role_info(role)
    keywords = role_info["keywords"]
    
    # Score each result based on role relevance
    scored_results = []
    for result in results:
        text = result.get("text", "").lower()
        base_score = result.get("score", 0.0)
        
        # Boost score if text contains role-specific keywords
        keyword_boost = sum(0.1 for kw in keywords if kw in text)
        
        # Apply role-specific filters
        role_normalized = normalize_role(role)
        
        if role_normalized == "product_lead":
            # Boost results with metrics and business data
            if any(word in text for word in ["success rate", "volume", "conversion", "users", "transactions"]):
                keyword_boost += 0.2
        
        elif role_normalized == "tech_lead":
            # Boost results with technical details
            if any(word in text for word in ["error", "api", "latency", "integration", "status code"]):
                keyword_boost += 0.2
        
        elif role_normalized == "compliance_lead":
            # Boost results with compliance information
            if any(word in text for word in ["kyc", "aml", "audit", "compliance", "risk"]):
                keyword_boost += 0.2
        
        elif role_normalized == "bank_alliance_lead":
            # Boost results with partnership data
            if any(word in text for word in ["sla", "partner", "bank", "integration", "uptime"]):
                keyword_boost += 0.2
        
        final_score = base_score + keyword_boost
        
        scored_results.append({
            **result,
            "score": final_score,
            "role_relevance": keyword_boost
        })
    
    # Sort by final score
    scored_results.sort(key=lambda x: x["score"], reverse=True)
    
    return scored_results

def format_response_for_role(answer: str, role: str, citations: List[str], confidence: float) -> Dict[str, Any]:
    """
    Format the response with role-specific enhancements.
    
    Args:
        answer: Generated answer text
        role: Stakeholder role
        citations: List of source citations
        confidence: Confidence score
    
    Returns:
        Formatted response dict
    """
    role_info = get_role_info(role)
    
    # Add role-specific prefix if appropriate
    prefix = ""
    if confidence > 0.7:
        prefix = f"[{role_info['name']} View] "
    
    # Add role-specific recommendations
    recommendations = []
    role_normalized = normalize_role(role)
    
    if role_normalized == "product_lead" and confidence > 0.6:
        recommendations.append("Consider analyzing trends over time for better insights")
    elif role_normalized == "tech_lead" and confidence > 0.6:
        recommendations.append("Check system logs for detailed error traces")
    elif role_normalized == "compliance_lead" and confidence > 0.6:
        recommendations.append("Ensure audit trails are documented")
    elif role_normalized == "bank_alliance_lead" and confidence > 0.6:
        recommendations.append("Review partnership SLA agreements")
    
    return {
        "answer": prefix + answer,
        "role": role_normalized,
        "role_name": role_info["name"],
        "citations": citations,
        "confidence": confidence,
        "recommendations": recommendations,
        "response_style": role_info["response_style"]
    }
