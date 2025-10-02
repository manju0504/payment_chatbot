from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Optional, List
import time

from chatbot.query_router import route_and_process_query

router = APIRouter(prefix="/api", tags=["chat"])

class ChatBody(BaseModel):
    role: str = "product_lead"
    message: str
    user_id: Optional[str] = None
    restrict_doc_ids: Optional[List[str]] = None

@router.post("/chat")
async def chat_endpoint(body: ChatBody, request: Request):
    if not (body.message or "").strip():
        raise HTTPException(400, "Empty message")
    t0 = time.time()
    uid = body.user_id or request.headers.get("X-User-Id") or "anonymous"
    result = route_and_process_query(
        query=body.message,
        role=body.role,
        user_id=uid,
        restrict_doc_ids=body.restrict_doc_ids
    )
    result["latency_ms"] = int((time.time() - t0) * 1000)
    return result
