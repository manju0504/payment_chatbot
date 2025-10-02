# services/web_search.py
# Web search integration for general knowledge queries
# Supports: Google Custom Search, DuckDuckGo, Wikipedia

from __future__ import annotations
import os
from typing import List, Dict, Any
import requests
import logging
from duckduckgo_search import DDGS
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)

# Google Custom Search API credentials from .env file
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
GOOGLE_CSE_ID = os.getenv("GOOGLE_CSE_ID", "").strip()

# Log configuration status on module load
if GOOGLE_API_KEY and GOOGLE_CSE_ID:
    logger.info("✓ Google Custom Search API credentials loaded successfully")
else:
    logger.warning("⚠ Google Custom Search API credentials not found in .env")

def _google_cse(query: str, max_results: int = 6) -> List[Dict[str, Any]]:
    """
    Search using Google Custom Search Engine.
    Requires GOOGLE_API_KEY and GOOGLE_CSE_ID environment variables.
    """
    if not GOOGLE_API_KEY or not GOOGLE_CSE_ID:
        logger.error(f"Google CSE credentials missing - API_KEY: {bool(GOOGLE_API_KEY)}, CSE_ID: {bool(GOOGLE_CSE_ID)}")
        return []
    
    try:
        url = "https://www.googleapis.com/customsearch/v1"
        params = {
            "key": GOOGLE_API_KEY,
            "cx": GOOGLE_CSE_ID,
            "q": query,
            "num": min(max_results, 10),
            "safe": "active",
        }
        logger.info(f"Calling Google CSE API for query: {query}")
        r = requests.get(url, params=params, timeout=10)
        
        # Log response status
        logger.info(f"Google API response status: {r.status_code}")
        
        if r.status_code != 200:
            logger.error(f"Google API error: {r.status_code} - {r.text}")
            return []
        
        data = r.json()
        
        # Check for API errors in response
        if "error" in data:
            logger.error(f"Google API returned error: {data['error']}")
            return []
        
        # Check if results exist
        if "items" not in data:
            logger.warning(f"Google API returned no items. Response: {data}")
            return []
        
        out: List[Dict[str, Any]] = []
        for item in data.get("items", [])[:max_results]:
            out.append({
                "title": item.get("title", ""),
                "snippet": item.get("snippet", ""),
                "link": item.get("link", ""),
                "source": "google",
            })
        
        logger.info(f"Successfully retrieved {len(out)} results from Google CSE")
        return out
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Google CSE request failed: {str(e)}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error in Google CSE: {str(e)}")
        return []

def _ddg(query: str, max_results: int = 6) -> List[Dict[str, Any]]:
    try:
        out: List[Dict[str, Any]] = []
        with DDGS() as ddg:
            for it in ddg.text(query, max_results=max_results, safesearch="moderate"):
                out.append({
                    "title": it.get("title") or "",
                    "snippet": it.get("body") or "",
                    "link": it.get("href") or "",
                    "source": "ddg",
                })
        return out
    except Exception:
        return []

def _wikipedia_snippet(query: str) -> List[Dict[str, Any]]:
    """
    Very small boost for general facts; uses Wikipedia REST summary.
    """
    try:
        # find page via DDG with site:wikipedia
        with DDGS() as ddg:
            hits = list(ddg.text(f"site:wikipedia.org {query}", max_results=1))
            if not hits:
                return []
            title = (hits[0].get("title") or "").split(" - ")[0]
        # fetch summary
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
        r = requests.get(url, timeout=8)
        if r.status_code != 200:
            return []
        j = r.json()
        return [{
            "title": j.get("title", "Wikipedia"),
            "snippet": j.get("extract", ""),
            "link": j.get("content_urls", {}).get("desktop", {}).get("page", ""),
            "source": "wikipedia",
        }]
    except Exception:
        return []

def web_search(query: str, max_results: int = 6) -> List[Dict[str, Any]]:
    """
    Perform web search using ONLY Google Custom Search API.
    
    Search strategy:
    - Google Custom Search API exclusively
    - Requires GOOGLE_API_KEY and GOOGLE_CSE_ID in .env
    
    Args:
        query: Search query
        max_results: Maximum number of results to return
    
    Returns:
        List of dicts with {title, snippet, link, source}
    
    Examples:
        >>> web_search("What is UPI payment?")
        >>> web_search("Who is the prime minister of India?")
        >>> web_search("How does blockchain work?")
    
    Note:
        Requires Google API credentials in .env file:
        - GOOGLE_API_KEY=your_api_key
        - GOOGLE_CSE_ID=your_search_engine_id
    """
    logger.info(f"Web search triggered for: {query[:50]}...")
    
    # Use ONLY Google Custom Search
    logger.info("Using Google Custom Search API")
    hits = _google_cse(query, max_results=max_results)
    
    if hits:
        logger.info(f"Google CSE returned {len(hits)} results")
    else:
        logger.error("Google CSE returned no results. Check API credentials in .env")
    
    return hits
