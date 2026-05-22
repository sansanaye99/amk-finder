"""
web_search.py — Smart web search for AMK programme queries
"""

import hashlib
import time
from src.config import WEB_SEARCH_TIMEOUT, WEB_CACHE_TTL
from typing import List

_cache: dict = {}

def _key(q: str) -> str:
    return hashlib.md5(q.lower().strip().encode()).hexdigest()

def _do_search(query: str, max_results: int = 5) -> List[dict]:
    try:
        from ddgs import DDGS
        with DDGS(timeout=WEB_SEARCH_TIMEOUT) as ddgs:
            return [
                {
                    "title":   r.get("title", ""),
                    "url":     r.get("href", ""),
                    "snippet": r.get("body", "")[:500],
                }
                for r in ddgs.text(query, region="fi-fi", safesearch="moderate", max_results=max_results)
            ]
    except Exception as e:
        return [{"title": "Search error", "url": "", "snippet": str(e)}]

def cached_search(query: str, max_results: int = 5) -> List[dict]:
    k = _key(query)
    if k in _cache:
        ts, results = _cache[k]
        if time.time() - ts < WEB_CACHE_TTL:
            return results
    results = _do_search(query, max_results)
    _cache[k] = (time.time(), results)
    return results

SEARCH_TRIGGERS = [
    "where can i study", "which schools", "what schools", "schools offer",
    "want to study", "i want to study", "study software", "study nursing",
    "study business", "study engineering", "study physiotherapy",
    "study biomedical", "study design", "study tourism", "study ict",
    "tell me more", "more about", "details about", "information about",
    "entry requirements", "how to apply", "curriculum", "subjects",
    "what programmes", "all programmes", "what does", "offered at",
    "available in finland", "amk offer", "uas offer",
]

def needs_web_search(question: str) -> bool:
    """Only search when the question is actually about programmes/schools."""
    q = question.lower()
    return any(t in q for t in SEARCH_TRIGGERS)


def search_for_question(question: str) -> str:
    """
    Run smart searches based on question type.
    Returns formatted context string for LLM prompt.
    """
    q = question.lower()

    # Detect question intent
    is_list_query = any(w in q for w in [
        "where can i study", "which schools", "what schools",
        "schools offer", "universities offer", "amk offer",
        "study software", "study nursing", "study business",
        "study engineering", "study physiotherapy", "study biomedical",
        "want to study", "i want to study", "available in finland"
    ])

    is_detail_query = any(w in q for w in [
        "tell me more", "more about", "details about", "information about",
        "what is the", "how is the", "describe", "explain",
        "what does", "what do", "entry requirements", "how to apply",
        "curriculum", "subjects", "courses", "specialisation",
        "career", "job", "graduate", "tuition", "fee", "cost",
        "duration", "years", "credits"
    ])

    all_results = []
    seen = set()

    def add_results(results):
        for r in results:
            if r["url"] not in seen:
                seen.add(r["url"])
                all_results.append(r)

    if is_list_query:
        add_results(cached_search(f"{question} Finland AMK UAS bachelor degree studyinfo", 5))
    elif is_detail_query:
        add_results(cached_search(f"{question} Finland AMK programme details curriculum admission", 5))
    else:
        add_results(cached_search(f"{question} Finland AMK university applied sciences", 5))

    return format_results(all_results[:5])  # max 5 results — fast and enough

def format_results(results: List[dict]) -> str:
    if not results:
        return ""
    lines = []
    for i, r in enumerate(results, 1):
        lines.append(f"[{i}] {r['title']}")
        lines.append(r["snippet"])
        lines.append(f"Source: {r['url']}\n")
    return "\n".join(lines)

# Keep these for backwards compatibility
def internet_search(question: str, max_results: int = 4) -> List[dict]:
    return cached_search(f"{question} Finland AMK UAS", max_results)

def format_web_results(results: List[dict]) -> str:
    return format_results(results)
