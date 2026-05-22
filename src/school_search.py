"""
school_search.py
Helpers for school-specific queries (list all schools, find by city, etc.)
Uses the same ChromaDB but with targeted queries.
"""

from src.programme_search import get_rag_context


SCHOOL_LIST_QUERY = "AMK UAS school name city campus location Finland"
ADMISSION_QUERY   = "admission application apply AMK Finland Studyinfo requirements"


def get_school_list_context() -> str:
    """Return context chunks most relevant to listing all schools."""
    return get_rag_context(SCHOOL_LIST_QUERY)


def get_admission_context() -> str:
    """Return context chunks about admission / application process."""
    return get_rag_context(ADMISSION_QUERY)


def get_context_for_field(field: str) -> str:
    """
    Return context for a specific study field.
    e.g. field = 'software engineering' or 'nursing'
    """
    query = f"{field} AMK UAS programme study Finland"
    return get_rag_context(query)


# Pre-defined study fields for the sidebar example buttons
STUDY_FIELDS = [
    "software engineering",
    "nursing",
    "business administration",
    "biomedical laboratory science",
    "civil engineering",
    "social services",
    "physiotherapy",
    "information technology",
]
