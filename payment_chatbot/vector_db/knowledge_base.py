# vector_db/knowledge_base.py
# Per-user vector-based knowledge base with semantic embeddings

import json, time, re, uuid
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import logging
from rank_bm25 import BM25Okapi
from .embedding_service import chunk_text, encode_text
from .vector_search import invalidate_cache

logger = logging.getLogger(__name__)

INDEX_DIR = Path("data/index")
INDEX_DIR.mkdir(parents=True, exist_ok=True)

# Cache: (user_id, restrict_doc_ids tuple|None) -> {"bm25", "chunks", "corpus_tokens"}
_cache: Dict[Tuple[str, Optional[Tuple[str, ...]]], Dict[str, Any]] = {}

def _tokenize(t: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", (t or "").lower())

def _user_doc_files(user_id: str) -> List[Path]:
    return sorted(INDEX_DIR.glob(f"{user_id}__*.json"))

def save_document(user_id: str, filename: str, text: str, generate_embeddings: bool = True) -> Dict[str, Any]:
    """
    Persist a document's chunks for `user_id` with vector embeddings and invalidate cache.
    Returns metadata for the UI.
    
    Args:
        user_id: User identifier
        filename: Original filename
        text: Document text content
        generate_embeddings: Whether to generate and save embeddings (default: True)
    """
    if not (text or "").strip():
        raise ValueError("Document has no extractable text.")

    MAX_CHARS = 1_500_000  # cap extreme docs (~1.5MB of text)
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]

    # Chunk the text
    chunk_texts = chunk_text(text, 800, 120)
    chunks = []
    
    for i, seg in enumerate(chunk_texts):
        seg = (seg or "").strip()
        if not seg:
            continue
        chunks.append({"chunk_id": i, "text": seg})

    if not chunks:
        raise ValueError("No readable chunks found after processing the file.")

    # Generate embeddings for all chunks
    if generate_embeddings:
        try:
            logger.info(f"Generating embeddings for {len(chunks)} chunks...")
            chunk_texts_list = [c["text"] for c in chunks]
            embeddings = encode_text(chunk_texts_list)
            
            # Add embeddings to chunks
            for i, chunk in enumerate(chunks):
                chunk["embedding"] = embeddings[i].tolist()  # Convert numpy to list for JSON
                
            logger.info(f"Successfully generated embeddings")
        except Exception as e:
            logger.warning(f"Failed to generate embeddings: {e}")
            # Continue without embeddings

    doc_id = f"{int(time.time())}-{uuid.uuid4().hex[:8]}"
    ext = Path(filename).suffix.lower() or "txt"

    meta = {
        "doc_id": doc_id,
        "filename": filename,
        "doc_type": ext,
        "chars_indexed": sum(len(c["text"]) for c in chunks),
        "chunks": len(chunks),
        "has_embeddings": generate_embeddings,
        "created_ts": int(time.time()),
    }

    payload = {"meta": meta, "chunks": [{"doc_id": doc_id, "source": filename, **c} for c in chunks]}
    (INDEX_DIR / f"{user_id}__{doc_id}.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )

    # Invalidate caches for this user
    for key in list(_cache.keys()):
        if key[0] == user_id:
            _cache.pop(key, None)
    
    # Invalidate vector cache
    invalidate_cache(user_id)

    return meta

def _build_bm25_for_user(user_id: str, restrict_doc_ids: Optional[List[str]] = None) -> Dict[str, Any]:
    files = _user_doc_files(user_id)
    restrict = set(restrict_doc_ids or [])
    all_chunks = []
    for p in files:
        data = json.loads(p.read_text(encoding="utf-8"))
        if restrict and data["meta"]["doc_id"] not in restrict:
            continue
        all_chunks.extend(data.get("chunks", []))

    if not all_chunks:
        return {"bm25": None, "chunks": [], "corpus_tokens": []}

    corpus_tokens = [_tokenize(c["text"]) for c in all_chunks]
    bm25 = BM25Okapi(corpus_tokens)
    return {"bm25": bm25, "chunks": all_chunks, "corpus_tokens": corpus_tokens}

def search(
    user_id: str,
    query: str,
    top_k: int = 5,
    restrict_doc_ids: Optional[List[str]] = None
) -> List[Dict[str, Any]]:
    """
    Return top_k chunk hits with fields {text, source, doc_id, score}.
    """
    key = (user_id, tuple(sorted(restrict_doc_ids)) if restrict_doc_ids else None)
    entry = _cache.get(key)
    if not entry:
        entry = _build_bm25_for_user(user_id, restrict_doc_ids)
        _cache[key] = entry

    bm25 = entry.get("bm25")
    if not bm25:
        return []

    tokens = _tokenize(query)
    if not tokens:
        return []

    scores = bm25.get_scores(tokens)
    idxs = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:max(1, top_k)]
    hits: List[Dict[str, Any]] = []
    for i in idxs:
        c = entry["chunks"][i]
        hits.append({
            "text": c["text"],
            "source": c.get("source", "?"),
            "doc_id": c.get("doc_id", "?"),
            "score": float(scores[i]),
        })
    return hits
