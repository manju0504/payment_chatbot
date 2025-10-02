# services/qa_inference.py
from __future__ import annotations
from typing import List, Tuple, Dict, Any
import re
from transformers import pipeline
from rank_bm25 import BM25Okapi

# Load once
qa_model = pipeline("question-answering", model="deepset/roberta-base-squad2")

def _normalize(items: Any, kind: str, max_items: int, max_chars: int) -> List[Tuple[str, str]]:
    """
    Normalize doc/web hits → [(context_text, citation_tag)]
    kind in {"doc","web"}
    """
    out: List[Tuple[str, str]] = []
    if isinstance(items, list):
        for h in items[:max_items]:
            if isinstance(h, dict):
                if kind == "doc":
                    txt = h.get("text") or h.get("chunk") or h.get("content") or ""
                    src = h.get("source") or h.get("doc_id") or "document"
                    cite = f"doc:{src}"
                else:
                    txt = h.get("snippet") or h.get("body") or h.get("description") or ""
                    title = h.get("title") or ""
                    cite = f"web:{title}" if title else "web"
            else:
                txt = str(h)
                cite = kind
            txt = (txt or "").strip()
            if txt:
                out.append((txt[:max_chars], cite))
    elif isinstance(items, str):
        s = items.strip()
        if s:
            out.append((s[:max_chars], kind))
    return out

def _tok(text: str) -> List[str]:
    return [t for t in text.lower().split() if t.isascii()]

def _bm25_rerank(question: str, contexts: List[Tuple[str, str]], top_k: int) -> List[Tuple[str, str]]:
    if not contexts:
        return []
    corpus = [_tok(c[0]) for c in contexts]
    bm25 = BM25Okapi(corpus)
    scores = bm25.get_scores(_tok(question))
    ranked = sorted(zip(contexts, scores), key=lambda x: x[1], reverse=True)
    return [c for (c, _) in ranked[:top_k]]

def _find_sentence_boundaries(text: str, start_pos: int, end_pos: int) -> Tuple[int, int]:
    """
    Find proper sentence boundaries around a span.
    Returns (sentence_start, sentence_end) positions.
    """
    # Find the start of the sentence (look backwards for sentence terminators)
    sentence_start = start_pos
    for i in range(start_pos - 1, max(0, start_pos - 400), -1):
        if text[i] in '.!?' and i + 1 < len(text):
            # Check if this is a real sentence boundary, not a list item or abbreviation
            next_char = text[i + 1] if i + 1 < len(text) else ''
            prev_chars = text[max(0, i-2):i] if i >= 2 else ''
            
            # Skip if it's a numbered list (e.g., "1. ", "2. ")
            if prev_chars and prev_chars[-1].isdigit():
                continue
            
            # Skip common abbreviations
            if prev_chars.lower() in ['dr', 'mr', 'ms', 'vs', 'etc', 'inc']:
                continue
            
            # Valid sentence boundary: followed by space and capital letter or newline
            if next_char.isspace() and (i + 2 >= len(text) or text[i + 2].isupper() or text[i + 1] == '\n'):
                sentence_start = i + 1
                break
        elif text[i] == '\n' and i + 1 < len(text) and text[i + 1] == '\n':
            # Double newline is a paragraph boundary
            sentence_start = i + 2
            break
        elif i == 0:
            sentence_start = 0
            break
    
    # Find the end of the sentence (look forwards for sentence terminators)
    sentence_end = end_pos
    for i in range(end_pos, min(len(text), end_pos + 400)):
        if text[i] in '.!?':
            # Check if this is a real sentence boundary
            next_char = text[i + 1] if i + 1 < len(text) else ''
            prev_char = text[i - 1] if i >= 1 else ''
            
            # Skip numbered lists
            if prev_char.isdigit():
                continue
            
            # Valid sentence boundary
            if i + 1 >= len(text) or next_char.isspace():
                # Look ahead to see if next sentence starts with capital or it's end of text
                if i + 2 >= len(text) or text[i + 2].isupper() or next_char == '\n':
                    sentence_end = i + 1
                    break
        elif text[i] == '\n' and i + 1 < len(text) and text[i + 1] == '\n':
            # Double newline is a paragraph boundary
            sentence_end = i
            break
        elif i == len(text) - 1:
            sentence_end = len(text)
            break
    
    return sentence_start, sentence_end

def _clean_sentence(window: str) -> str:
    """
    Clean and format a text window to contain complete sentences.
    Returns substantial answers (up to 1000 chars) instead of truncating.
    """
    # Normalize whitespace but keep paragraph structure
    text = ' '.join(window.split())
    
    if not text:
        return ""
    
    # For any content, just split into sentences and return a good amount
    sentences = re.split(r'(?<=[.!?])\s+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if not sentences:
        # No proper sentences, return first 1000 chars
        return text.strip()[:1000]
    
    # Take multiple complete sentences (up to ~1000 chars for detailed answers)
    result = []
    char_count = 0
    for sent in sentences[:15]:  # Allow up to 15 sentences for detailed answers
        if char_count + len(sent) > 1000:
            # Only stop if we already have at least 200 chars
            if char_count > 200:
                break
        result.append(sent)
        char_count += len(sent) + 1
    
    # If we got very little, return more of the original text
    if not result or char_count < 100:
        return text.strip()[:1000]
    
    output = ' '.join(result)
    
    # Ensure it ends with proper punctuation
    if output and not output[-1] in '.!?:':
        output += '.'
    
    return output

def _is_answer_relevant(question: str, answer: str) -> bool:
    """
    Check if answer actually addresses the question asked.
    Uses keyword matching ratio without hardcoded domain terms.
    """
    q_lower = question.lower()
    a_lower = answer.lower()
    
    # Extract key terms from question (exclude common words)
    stop_words = {"what", "when", "where", "why", "how", "who", "is", "are", "the", "a", "an", 
                  "show", "me", "tell", "explain", "describe", "give", "find", "many", "much", "of"}
    q_words = [w for w in q_lower.split() if len(w) > 2 and w not in stop_words]
    
    # Special case: "who is X" questions - answer should have proper nouns (capitalized names)
    if q_lower.startswith(("who is", "who's")) or " who is " in q_lower:
        # Check for proper nouns (sequences of capitalized words)
        has_proper_nouns = bool(re.search(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', answer))
        
        # If asking "who" but answer has no capitalized names, likely not relevant
        if not has_proper_nouns:
            return False
    
    # If no meaningful words left after filtering, be strict
    if not q_words:
        return len(answer) < 100
    
    # Count how many question keywords appear in the answer
    matches = sum(1 for word in q_words if word in a_lower)
    match_ratio = matches / len(q_words) if q_words else 0
    
    # Need at least 50% of keywords to match for relevance
    if match_ratio >= 0.5:
        return True
    
    # For partial matches (30-50%), check if answer is focused on the topic
    if match_ratio >= 0.3:
        # If answer contains question keywords in first 200 chars, likely relevant
        first_part = a_lower[:200]
        early_matches = sum(1 for word in q_words if word in first_part)
        if early_matches >= len(q_words) * 0.4:
            return True
    
    return False

def _best_span_to_sentence(question: str, contexts: List[Tuple[str, str]]) -> Tuple[str, float, str]:
    """
    Run QA on each context. If the span is too short, convert to a sentence window.
    Returns (answer_text, score, citation)
    """
    best: Tuple[str, float, str] = ("", 0.0, "")
    MIN_CONFIDENCE = 0.15  # Reject very low confidence answers
    
    for ctx, cite in contexts:
        try:
            res = qa_model(question=question, context=ctx)
            score = float(res.get("score", 0.0))
            ans = (res.get("answer") or "").strip()
            start, end = res.get("start", None), res.get("end", None)
            
            # Reject very low confidence answers
            if score < MIN_CONFIDENCE:
                continue

            # If model gives a very short label-like span, expand to complete sentences
            if (not ans) or len(ans) < 20 or ans.endswith(("feature", "payments", "benefits", "errors", "patterns")):
                if isinstance(start, int) and isinstance(end, int):
                    # Find proper sentence boundaries
                    sent_start, sent_end = _find_sentence_boundaries(ctx, start, end)
                    window = ctx[sent_start:sent_end].strip()
                    
                    # Clean up the extracted window
                    if window:
                        cleaned = _clean_sentence(window)
                        if len(cleaned) >= len(ans) and len(cleaned) > 20:
                            ans = cleaned

            if len(ans) < 2:
                continue
            
            # Check if answer is relevant to the question
            if not _is_answer_relevant(question, ans):
                # Penalize irrelevant answers
                score = score * 0.3
                if score < MIN_CONFIDENCE:
                    continue

            if score > best[1]:
                best = (ans, score, cite)
        except Exception:
            continue
    return best

def answer_from_context(query: str, doc_hits: Any = None, web_hits: Any = None) -> Tuple[str, List[str], float]:
    """
    Returns (answer, citations, confidence).
    - Normalizes & merges contexts
    - BM25 rerank
    - QA span → sentence expansion
    - Fallback: best snippet
    """
    q = (query or "").strip()
    if not q:
        return "Please enter a question.", [], 0.0

    doc_ctx = _normalize(doc_hits, "doc", max_items=10, max_chars=3000)
    web_ctx = _normalize(web_hits, "web", max_items=10, max_chars=2000)
    contexts = doc_ctx + web_ctx

    if not contexts:
        return "I couldn't find grounded information for that question.", [], 0.5

    reranked = _bm25_rerank(q, contexts, top_k=6)

    # Also try a concatenated context of the top-3 to improve definitions
    concat_ctx = " \n\n ".join([c for c, _ in reranked[:3]])
    if concat_ctx:
        reranked = [(concat_ctx, reranked[0][1])] + reranked

    ans, score, cite = _best_span_to_sentence(q, reranked)

    if not ans:
        # fallback to best snippet text only if it's actually relevant
        best_text, best_cite = reranked[0]
        cleaned = _clean_sentence(best_text)
        
        has_docs = bool(doc_ctx)
        has_web = bool(web_ctx)
        
        # Check if the snippet is relevant to the question
        if _is_answer_relevant(q, cleaned):
            # Only return if it passes relevance check
            return cleaned, [best_cite], 0.55
        else:
            # No relevant answer found - return low confidence to trigger web search
            if has_docs and not has_web:
                # Found docs but no relevant answer - low confidence triggers web search
                return cleaned, [best_cite], 0.35
            elif has_web and not has_docs:
                return ("I searched the web but couldn't find a specific answer. "
                       "Try uploading relevant documents or rephrasing your question."), [], 0.3
            else:
                return ("I couldn't find a specific answer to your question. "
                       "Please upload relevant documents or try rephrasing."), [], 0.3

    # Boost confidence for document-based answers
    # Increased base from 0.65 to 0.70 to prefer documents over web search
    conf = 0.70 + min(0.25, score * 0.3)
    return ans, ([cite] if cite else []), round(conf, 2)
