# api/document_upload.py
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Header
from typing import Optional, List
import logging
import os
import glob
import json
from pathlib import Path
from storage.store import ingest_bytes

logger = logging.getLogger("upload")
router = APIRouter(prefix="/api", tags=["upload"])

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    user_id: Optional[str] = Form(None),
):
    """
    Upload + index document. Returns:
      { ok: true, doc_id, filename, doc_type, chars_indexed, chunks }
    """
    uid = (user_id or "anonymous").strip() or "anonymous"
    try:
        content = await file.read()
        if not content:
            raise HTTPException(400, "Empty file.")
        meta = ingest_bytes(uid, file.filename or "document", content)
        logger.info("Upload ok user=%s file=%s doc_id=%s chunks=%s",
                    uid, file.filename, meta.get("doc_id"), meta.get("chunks"))
        return {"ok": True, **meta}
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning("Upload bad user=%s file=%s: %s", uid, file.filename, e)
        raise HTTPException(400, str(e))
    except Exception as e:
        logger.exception("Upload crashed user=%s file=%s", uid, file.filename)
        # expose reason to UI as 400 (avoid mysterious 500s)
        raise HTTPException(400, f"Upload failed: {e}")

@router.get("/documents")
async def list_documents(x_user_id: Optional[str] = Header(None)):
    """
    List all documents for a user.
    Returns: { documents: [{doc_id, filename, doc_type, chunks, chars_indexed, created_ts}] }
    """
    user_id = (x_user_id or "user123").strip() or "user123"
    
    try:
        index_dir = Path("data/index")
        if not index_dir.exists():
            return {"documents": []}
        
        # Find all index files for this user
        pattern = f"{user_id}__*.json"
        files = list(index_dir.glob(pattern))
        
        documents = []
        for file_path in files:
            try:
                data = json.loads(file_path.read_text(encoding="utf-8"))
                meta = data.get("meta", {})
                documents.append({
                    "doc_id": meta.get("doc_id"),
                    "filename": meta.get("filename"),
                    "doc_type": meta.get("doc_type"),
                    "chunks": meta.get("chunks"),
                    "chars_indexed": meta.get("chars_indexed"),
                    "created_ts": meta.get("created_ts"),
                    "has_embeddings": meta.get("has_embeddings", False)
                })
            except Exception as e:
                logger.warning(f"Failed to read index file {file_path}: {e}")
                continue
        
        # Sort by created_ts descending (newest first)
        documents.sort(key=lambda x: x.get("created_ts", 0), reverse=True)
        
        logger.info(f"Listed {len(documents)} documents for user={user_id}")
        return {"documents": documents}
        
    except Exception as e:
        logger.exception(f"Failed to list documents for user={user_id}")
        raise HTTPException(500, f"Failed to list documents: {e}")
