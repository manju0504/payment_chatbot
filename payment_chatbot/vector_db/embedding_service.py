# vector_db/embedding_service.py
# Vector embeddings using sentence-transformers for semantic search

from typing import List, Union
import numpy as np
from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)

# Global model instance
_embedding_model = None

def get_embedding_model():
    """Load and cache the embedding model"""
    global _embedding_model
    if _embedding_model is None:
        logger.info("Loading sentence-transformers model: all-MiniLM-L6-v2")
        _embedding_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    return _embedding_model

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> List[str]:
    """
    Split text into overlapping chunks with sentence awareness.
    Tries to break at sentence boundaries to preserve context.
    
    Args:
        text: Text to chunk
        chunk_size: Target chunk size in characters
        overlap: Overlap between chunks
    
    Returns:
        List of text chunks
    """
    if not text:
        return []

    chunk_size = max(200, int(chunk_size))
    overlap = max(0, int(overlap))
    if overlap >= chunk_size:
        overlap = chunk_size // 5

    # Split into sentences (simple approach)
    import re
    # Split on sentence boundaries: period/question/exclamation followed by space and capital
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
    
    # If no proper sentences found, fall back to character splitting
    if len(sentences) == 1:
        return _simple_chunk_text(text, chunk_size, overlap)
    
    chunks = []
    current_chunk = []
    current_length = 0
    
    for sentence in sentences:
        sentence_len = len(sentence)
        
        # If single sentence is too long, split it
        if sentence_len > chunk_size * 1.5:
            # Flush current chunk if exists
            if current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = []
                current_length = 0
            
            # Split long sentence by character
            for i in range(0, sentence_len, chunk_size - overlap):
                chunks.append(sentence[i:i + chunk_size])
            continue
        
        # Check if adding this sentence exceeds chunk size
        if current_length + sentence_len > chunk_size and current_chunk:
            # Save current chunk
            chunk_text = ' '.join(current_chunk)
            chunks.append(chunk_text)
            
            # Start new chunk with overlap (keep last few sentences)
            if len(chunk_text) > overlap and overlap > 0:
                # Keep sentences that fit in overlap
                overlap_sentences = []
                temp_len = 0
                for s in reversed(current_chunk):
                    if temp_len + len(s) + 1 > overlap:
                        break
                    overlap_sentences.insert(0, s)
                    temp_len += len(s) + 1
                current_chunk = overlap_sentences
                current_length = temp_len
            else:
                current_chunk = []
                current_length = 0
        
        # Add sentence to current chunk
        current_chunk.append(sentence)
        current_length += sentence_len + 1  # +1 for space
    
    # Add final chunk
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks if chunks else [text]

def _simple_chunk_text(text: str, chunk_size: int, overlap: int) -> List[str]:
    """Fallback: simple character-based chunking"""
    n = len(text)
    i = 0
    out: List[str] = []
    while i < n:
        j = min(i + chunk_size, n)
        seg = text[i:j]
        if seg:
            out.append(seg)
        if j >= n:
            break
        i = j - overlap
        if i <= 0:
            i = j
    return out

def encode_text(texts: Union[str, List[str]], batch_size: int = 32) -> np.ndarray:
    """
    Generate embeddings for text(s) using sentence-transformers.
    
    Args:
        texts: Single text or list of texts to encode
        batch_size: Batch size for encoding
    
    Returns:
        numpy array of embeddings (single vector or matrix)
    """
    model = get_embedding_model()
    
    if isinstance(texts, str):
        texts = [texts]
    
    if not texts:
        return np.array([])
    
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=False,
        convert_to_numpy=True
    )
    
    return embeddings

def compute_similarity(query_embedding: np.ndarray, doc_embeddings: np.ndarray) -> np.ndarray:
    """
    Compute cosine similarity between query and document embeddings.
    
    Args:
        query_embedding: Query embedding vector (1D or 2D)
        doc_embeddings: Document embeddings matrix
    
    Returns:
        Similarity scores
    """
    if query_embedding.ndim == 1:
        query_embedding = query_embedding.reshape(1, -1)
    
    # Normalize vectors
    query_norm = query_embedding / (np.linalg.norm(query_embedding, axis=1, keepdims=True) + 1e-9)
    doc_norm = doc_embeddings / (np.linalg.norm(doc_embeddings, axis=1, keepdims=True) + 1e-9)
    
    # Compute cosine similarity
    similarities = np.dot(query_norm, doc_norm.T).flatten()
    
    return similarities
