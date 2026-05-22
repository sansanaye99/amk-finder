"""
programme_search.py — RAG retrieval + prompt builder with conversation memory
"""

from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

from src.config import EMBEDDING_MODEL, CHROMA_DIR, TOP_K_RESULTS


@lru_cache(maxsize=1)
def _get_db() -> Chroma:
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    return Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)


def chroma_is_ready() -> bool:
    path = Path(CHROMA_DIR)
    return path.exists() and any(path.iterdir())


def get_rag_context(question: str) -> str:
    if not chroma_is_ready():
        return "Vector DB not ready. Run: python -m src.data_pipeline"
    try:
        docs = _get_db().similarity_search(question, k=TOP_K_RESULTS)
    except Exception as e:
        return f"Vector DB error: {e}"
    if not docs:
        return "No relevant information found in local knowledge bank."
    parts = []
    for i, doc in enumerate(docs, 1):
        parts.append(f"[Local {i}]\n{doc.page_content.strip()[:500]}")
    return "\n\n".join(parts)


SYSTEM = """You are AMK Finder — an expert assistant helping students find and understand Finnish AMK/UAS programmes.

Your behaviour:
- When asked which schools offer a programme (e.g. software engineering), list ALL schools you find in the search results. Do not skip any.
- When asked for details about a specific programme or school, give FULL details: subjects, specialisations, career options, entry requirements, duration, language, tuition, and a description.
- ALWAYS use the internet search results as your PRIMARY source of information. Local knowledge bank is secondary.
- Use a clear Markdown table when listing multiple schools or programmes.
- Remember and use the CONVERSATION HISTORY — if the user asks a follow-up question, relate it to what was discussed before.
- Never make up information. If you do not find something, say so honestly.
- End every answer with: "For official information and applications, visit Studyinfo.fi or the school's official website."
"""


def build_prompt(
    question: str,
    local_context: str,
    web_context: str,
    history: Optional[List[dict]] = None,
) -> str:
    """
    Build the full LLM prompt including:
    - System instructions
    - Conversation history (so follow-up questions work correctly)
    - Local RAG context
    - Internet search results
    - Current question
    """

    # Format conversation history (last 6 messages max to keep prompt size reasonable)
    history_text = ""
    if history:
        recent = [m for m in history if m["role"] != "system"][-6:]
        if recent:
            lines = []
            for msg in recent:
                role = "Student" if msg["role"] == "user" else "AMK Finder"
                # Truncate long previous answers
                content = msg["content"][:400] + "..." if len(msg["content"]) > 400 else msg["content"]
                lines.append(f"{role}: {content}")
            history_text = "CONVERSATION SO FAR:\n" + "\n\n".join(lines) + "\n"

    web_section = ""
    if web_context and "Search error" not in web_context:
        web_section = f"INTERNET SEARCH RESULTS (primary source — use this to answer):\n{web_context}\n"

    return (
        f"{SYSTEM}\n\n"
        f"{history_text}\n"
        f"LOCAL KNOWLEDGE BANK (secondary source):\n{local_context}\n\n"
        f"{web_section}\n"
        f"Current student question: {question}\n\n"
        f"Answer (be detailed and complete):"
    )
