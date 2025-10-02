from services.qa_inference import get_final_answer

def generate_response(user_id, role, query, docs_context=""):
    """
    Generates structured response for user queries.
    """
    try:
        answer = get_final_answer(query, docs_context)
        return {
            "role": role,
            "answer": answer,
            "confidence": 0.95,
            "latency": "ok"
        }
    except Exception as e:
        return {
            "role": role,
            "answer": f"[Error generating response] {e}",
            "confidence": 0.0,
            "latency": "error"
        }
