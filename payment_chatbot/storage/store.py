# storage/store.py
import io, csv, json, time
from pathlib import Path
from typing import Dict, Any, List
import logging

from PyPDF2 import PdfReader
from docx import Document as DocxDocument
from vector_db.knowledge_base import save_document

logger = logging.getLogger("store")

BASE = Path("data")
DOCS_DIR = BASE / "docs"
HIST_DIR = BASE / "history"
for p in (DOCS_DIR, HIST_DIR):
    p.mkdir(parents=True, exist_ok=True)

ACCEPTED_EXTS = [".pdf", ".docx", ".txt", ".md", ".csv"]

def accepted_exts() -> List[str]:
    return ACCEPTED_EXTS

def _pdf_text(file_bytes: bytes) -> str:
    """
    Extract text from PDF using multiple strategies for best results.
    Tries pdfplumber first (better layout preservation), falls back to PyPDF2.
    """
    # Try pdfplumber first (better for complex layouts)
    try:
        import pdfplumber
        parts: List[str] = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page_num, page in enumerate(pdf.pages):
                try:
                    text = page.extract_text()
                    if text and text.strip():
                        parts.append(text.strip())
                except Exception as e:
                    logger.debug(f"pdfplumber failed on page {page_num}: {e}")
                    continue
        
        if parts:
            logger.debug(f"Extracted {len(parts)} pages using pdfplumber")
            return "\n\n".join(parts)
    except ImportError:
        logger.debug("pdfplumber not available, falling back to PyPDF2")
    except Exception as e:
        logger.warning(f"pdfplumber extraction failed: {e}, falling back to PyPDF2")
    
    # Fallback to PyPDF2
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
    except Exception as e:
        raise ValueError(f"PDF could not be opened: {e}")
    
    parts: List[str] = []
    for idx, page in enumerate(getattr(reader, "pages", [])):
        try:
            t = page.extract_text() or ""
        except Exception:
            t = ""
        if t.strip():
            parts.append(t.strip())
        else:
            logger.debug("PDF page %s produced no text (likely scanned).", idx)
    
    if not parts:
        raise ValueError("No text could be extracted from PDF. If this is a scanned document, OCR is required.")
    
    return "\n\n".join(parts)

def _docx_text(file_bytes: bytes) -> str:
    try:
        doc = DocxDocument(io.BytesIO(file_bytes))
    except Exception as e:
        raise ValueError(f"DOCX could not be opened: {e}")
    return "\n".join([p.text for p in doc.paragraphs if p.text and p.text.strip()]).strip()

def _csv_text(file_bytes: bytes) -> str:
    s = file_bytes.decode("utf-8", errors="ignore")
    buf = io.StringIO(s)
    rows = []
    for row in csv.reader(buf):
        if not row:
            continue
        rows.append(" ".join(x.strip() for x in row if x and x.strip()))
    return "\n".join(rows).strip()

def _txt_md_text(file_bytes: bytes) -> str:
    return file_bytes.decode("utf-8", errors="ignore").strip()

def _extract_text(file_bytes: bytes, filename: str) -> str:
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        return _pdf_text(file_bytes)
    if name.endswith(".docx"):
        return _docx_text(file_bytes)
    if name.endswith(".csv"):
        return _csv_text(file_bytes)
    if name.endswith(".txt") or name.endswith(".md"):
        return _txt_md_text(file_bytes)
    raise ValueError(f"Unsupported file type. Allowed: {ACCEPTED_EXTS}")

def save_history(user_id: str, question: str, answer: str, citations: List[str]):
    rec = {"ts": int(time.time()), "question": question, "answer": answer, "citations": citations}
    p = HIST_DIR / f"{user_id}.jsonl"
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def ingest_bytes(user_id: str, filename: str, file_bytes: bytes) -> Dict[str, Any]:
    if not filename:
        raise ValueError("No filename provided.")

    ext = Path(filename).suffix.lower()
    if ext not in ACCEPTED_EXTS:
        raise ValueError(f"Unsupported file type {ext}. Allowed: {ACCEPTED_EXTS}")

    try:
        text = _extract_text(file_bytes, filename)
    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"Could not read {filename}: {e}")

    if not text.strip():
        raise ValueError("No readable text found. If this is a scanned PDF, please upload a text-based PDF or DOCX/TXT/MD/CSV.")

    # Persist + index; returns {doc_id, filename, doc_type, chars_indexed, chunks}
    meta = save_document(user_id=user_id, filename=filename, text=text)
    return meta
