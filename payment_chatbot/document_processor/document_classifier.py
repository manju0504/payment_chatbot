def classify_text(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ["upi", "vpa@", "@upi", "collect request", "upi id", "txn id"]):
        return "UPI transaction logs"
    if any(k in t for k in ["api response", "status code", "integration", "callback", "webhook"]):
        return "Bank API integration responses"
    if any(k in t for k in ["kyc", "aml", "audit", "risk", "regulation", "compliance"]):
        return "Compliance audit reports"
    if any(k in t for k in ["sla", "service level", "uptime", "penalty", "breach", "partner"]):
        return "Partnership SLA documents"
    return "General"
