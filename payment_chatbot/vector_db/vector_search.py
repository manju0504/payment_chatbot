# vector_db/vector_search.py
# FAISS-based vector search for semantic document retrieval

import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging

try:
    import faiss
except ImportError:
    faiss = None
    logging.warning("FAISS not available, falling back to numpy-based search")

from .embedding_service import encode_text, compute_similarity

logger = logging.getLogger(__name__)

INDEX_DIR = Path("data") / "index"
INDEX_DIR.mkdir(parents=True, exist_ok=True)

# Cache for vector indices per user
_vector_cache: Dict[str, Dict[str, Any]] = {}

def _iter_user_chunks(user_id: str, restrict_doc_ids: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """Load all chunks for a user from disk"""
    out: List[Dict[str, Any]] = []
    restrict_set = set(restrict_doc_ids) if restrict_doc_ids else None
    
    for f in INDEX_DIR.glob(f"{user_id}__*.json"):
        try:
            obj = json.loads(f.read_text(encoding="utf-8"))
            meta = obj.get("meta", {})
            doc_id = meta.get("doc_id", "unknown")
            
            # Filter by doc_ids if specified
            if restrict_set and doc_id not in restrict_set:
                continue
            
            for ch in obj.get("chunks", []):
                chunk_data = {
                    "doc_id": doc_id,
                    "source": meta.get("filename", "unknown"),
                    "text": ch.get("text", ""),
                    "chunk_id": ch.get("chunk_id", 0),
                }
                
                # Include embedding if available
                if "embedding" in ch:
                    chunk_data["embedding"] = np.array(ch["embedding"])
                
                out.append(chunk_data)
        except Exception as e:
            logger.warning(f"Error loading index file {f}: {e}")
            continue
    
    return out

def build_vector_index(chunks: List[Dict[str, Any]]) -> Optional[Any]:
    """Build FAISS index from chunk embeddings"""
    if not chunks or not faiss:
        return None
    
    # Extract embeddings
    embeddings = []
    for c in chunks:
        if "embedding" in c:
            embeddings.append(c["embedding"])
        else:
            # Generate embedding on the fly
            emb = encode_text(c["text"])
            embeddings.append(emb)
            c["embedding"] = emb
    
    if not embeddings:
        return None
    
    embeddings = np.vstack(embeddings).astype('float32')
    
    # Build FAISS index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)  # Inner product (cosine similarity)
    
    # Normalize embeddings for cosine similarity
    faiss.normalize_L2(embeddings)
    index.add(embeddings)
    
    return index

def search(
    user_id: str,
    query: str,
    top_k: int = 5,
    restrict_doc_ids: Optional[List[str]] = None,
    use_cache: bool = True
) -> List[Dict[str, Any]]:
    """
    Perform semantic vector search for user documents.
    
    Args:
        user_id: User identifier
        query: Search query
        top_k: Number of results to return
        restrict_doc_ids: Optional list of doc_ids to restrict search
        use_cache: Whether to use cached index
    
    Returns:
        List of chunk results with scores
    """
    # Load chunks
    chunks = _iter_user_chunks(user_id, restrict_doc_ids)
    
    if not chunks:
        return []
    
    # Generate query embedding
    query_embedding = encode_text(query)
    
    if faiss and use_cache:
        # Use FAISS for efficient search
        cache_key = f"{user_id}_{','.join(sorted(restrict_doc_ids)) if restrict_doc_ids else 'all'}"
        
        if cache_key not in _vector_cache:
            index = build_vector_index(chunks)
            _vector_cache[cache_key] = {
                "index": index,
                "chunks": chunks
            }
        else:
            index = _vector_cache[cache_key]["index"]
            chunks = _vector_cache[cache_key]["chunks"]
        
        if index:
            # Normalize query
            query_norm = query_embedding.reshape(1, -1).astype('float32')
            faiss.normalize_L2(query_norm)
            
            # Search
            scores, indices = index.search(query_norm, min(top_k, len(chunks)))
            scores = scores[0]
            indices = indices[0]
            
            results = []
            for score, idx in zip(scores, indices):
                if idx < len(chunks):
                    chunk = chunks[idx].copy()
                    chunk["score"] = float(score)
                    # Remove embedding from result to save memory
                    chunk.pop("embedding", None)
                    results.append(chunk)
            
            return results
    
    # Fallback to numpy-based search
    embeddings = []
    for c in chunks:
        if "embedding" in c:
            embeddings.append(c["embedding"])
        else:
            emb = encode_text(c["text"])
            embeddings.append(emb)
    
    embeddings = np.vstack(embeddings)
    scores = compute_similarity(query_embedding, embeddings)
    
    # Sort by score
    top_indices = np.argsort(scores)[::-1][:top_k]
    
    results = []
    for idx in top_indices:
        chunk = chunks[idx].copy()
        chunk["score"] = float(scores[idx])
        chunk.pop("embedding", None)
        results.append(chunk)
    
    return results

def invalidate_cache(user_id: str):
    """Invalidate vector cache for a user"""
    keys_to_remove = [k for k in _vector_cache.keys() if k.startswith(f"{user_id}_")]
    for key in keys_to_remove:
        _vector_cache.pop(key, None)
