"""
programme_search.py — Simple CSV/PDF search for Streamlit Cloud deployment
No Ollama, no Chroma, no local model needed.
"""

from pathlib import Path
import pandas as pd
from pypdf import PdfReader

from src.config import CSV_DATA_DIR, PDF_DATA_DIR


def normalize(text):
    return str(text).lower().replace("-", " ").replace("_", " ")


def chroma_is_ready():
    csv_path = Path(CSV_DATA_DIR)
    pdf_path = Path(PDF_DATA_DIR)

    csv_ready = csv_path.exists() and len(list(csv_path.glob("*.csv"))) > 0
    pdf_ready = pdf_path.exists() and len(list(pdf_path.glob("*.pdf"))) > 0

    return csv_ready or pdf_ready


def get_keywords(question):
    stopwords = {
        "i", "want", "to", "study", "know", "about", "the", "a", "an",
        "in", "finland", "where", "can", "me", "tell", "please", "detail",
        "details", "programme", "program", "school", "schools", "amk", "uas",
        "which", "offer", "offers", "for", "and", "or", "is", "are"
    }

    words = normalize(question).replace("?", "").replace(".", "").split()
    keywords = [w for w in words if w not in stopwords and len(w) > 2]

    q = normalize(question)

    if "software" in q or "ict" in q or "computer" in q:
        keywords += ["software", "ict", "information", "technology", "engineering", "computer"]

    if "nursing" in q or "nurse" in q:
        keywords += ["nursing", "health", "care"]

    if "business" in q:
        keywords += ["business", "management", "administration"]

    if "biomedical" in q or "laboratory" in q:
        keywords += ["biomedical", "laboratory", "bioanalytics", "health"]

    return list(set(keywords))


def read_csv_context(question, max_rows=8):
    csv_path = Path(CSV_DATA_DIR)

    if not csv_path.exists():
        return ""

    keywords = get_keywords(question)
    matches = []

    for csv_file in csv_path.glob("*.csv"):
        try:
            df = pd.read_csv(csv_file)

            for _, row in df.iterrows():
                row_dict = row.to_dict()
                row_text = " ".join([normalize(v) for v in row_dict.values()])

                score = 0
                for keyword in keywords:
                    if keyword in row_text:
                        score += 1

                if score > 0:
                    matches.append((score, csv_file.name, row_dict))

        except Exception as e:
            matches.append((1, csv_file.name, {"error": str(e)}))

    matches.sort(key=lambda x: x[0], reverse=True)

    if not matches:
        return ""

    context = "CSV knowledge bank results:\n\n"

    for score, filename, row in matches[:max_rows]:
        context += f"Source file: {filename}\n"

        for key, value in row.items():
            value_text = str(value).strip()

            if value_text and value_text.lower() != "nan":
                context += f"{key}: {value_text}\n"

        context += "\n---\n"

    return context


def read_pdf_context(question, max_chars=1200):
    pdf_path = Path(PDF_DATA_DIR)

    if not pdf_path.exists():
        return ""

    keywords = get_keywords(question)

    best_pdf = None
    best_score = 0
    best_text = ""

    for pdf_file in pdf_path.glob("*.pdf"):
        try:
            reader = PdfReader(str(pdf_file))
            text = ""

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            search_text = normalize(text)

            score = 0
            for keyword in keywords:
                if keyword in search_text:
                    score += 1

            if score > best_score:
                best_score = score
                best_pdf = pdf_file.name
                best_text = text

        except Exception:
            continue

    if not best_pdf or best_score == 0:
        return ""

    return f"PDF knowledge bank result from {best_pdf}:\n\n{best_text[:max_chars]}"


def get_rag_context(question):
    csv_context = read_csv_context(question)
    pdf_context = read_pdf_context(question)

    context = ""

    if csv_context:
        context += csv_context

    if pdf_context:
        context += "\n\n" + pdf_context

    if not context.strip():
        return "No clear local CSV/PDF result found."

    return context
