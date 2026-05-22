from pathlib import Path
import pandas as pd
from functools import lru_cache
from pypdf import PdfReader

CSV_DIR = Path("data_sources/csv_data")
PDF_DIR = Path("data_sources/pdf_data")

STOPWORDS = {
    "i", "want", "to", "study", "know", "about", "the", "a", "an",
    "in", "finland", "where", "can", "me", "tell", "please", "detail",
    "details", "programme", "program", "school", "schools", "amk", "uas"
}

# --- keyword synonyms for fast topic detection ---
TOPIC_KEYWORDS = {
    "software":   ["software", "engineering", "ict", "information", "technology"],
    "biomedical": ["biomedical", "laboratory", "health", "bioanalytics"],
    "nursing":    ["nursing", "health", "care"],
    "business":   ["business", "management", "international"],
}


def clean_text(text):
    return str(text).strip()


def normalize(text):
    return str(text).lower().replace("-", " ").replace("_", " ")


def get_keywords(question):
    words = normalize(question).replace("?", "").replace(".", "").split()
    keywords = [w for w in words if w not in STOPWORDS and len(w) > 2]

    q = normalize(question)
    for trigger, extras in TOPIC_KEYWORDS.items():
        if trigger in q:
            keywords += extras

    return list(set(keywords))


@lru_cache(maxsize=1)
def load_csv_rows():
    rows = []
    if not CSV_DIR.exists():
        return rows

    for csv_file in CSV_DIR.glob("*.csv"):
        try:
            df = pd.read_csv(csv_file)
            for _, row in df.iterrows():
                data = {str(k): clean_text(v) for k, v in row.to_dict().items()}
                data["_source_file"] = csv_file.name
                data["_all_text"] = " ".join([normalize(v) for v in data.values()])
                rows.append(data)
        except Exception as e:
            rows.append({
                "error": f"Could not read {csv_file.name}: {e}",
                "_source_file": csv_file.name,
                "_all_text": ""
            })

    return rows


@lru_cache(maxsize=1)
def load_pdf_texts():
    pdf_texts = []
    if not PDF_DIR.exists():
        return pdf_texts

    for pdf_file in PDF_DIR.glob("*.pdf"):
        try:
            reader = PdfReader(str(pdf_file))
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            pdf_texts.append({
                "file": pdf_file.name,
                "text": text,
                "search_text": normalize(text)
            })
        except Exception as e:
            pdf_texts.append({
                "file": pdf_file.name,
                "text": f"Could not read PDF: {e}",
                "search_text": ""
            })

    return pdf_texts


def score_row(row, keywords):
    text = row.get("_all_text", "")
    return sum(1 for kw in keywords if kw in text)


def find_matching_rows(question, limit=8):
    rows = load_csv_rows()
    keywords = get_keywords(question)

    scored = [
        (score_row(row, keywords), row)
        for row in rows
    ]
    scored = [(s, r) for s, r in scored if s > 0]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [row for _, row in scored[:limit]]


def get_value(row, possible_names):
    for name in possible_names:
        for key in row.keys():
            if normalize(key) == normalize(name):
                value = row.get(key)
                if value and value != "nan":
                    return value
    return ""


def answer_school_list():
    rows = load_csv_rows()
    school_rows = [
        row for row in rows
        if "school" in normalize(row.get("_source_file", ""))
        or "amk_schools" in normalize(row.get("_source_file", ""))
    ] or rows

    schools, seen = [], set()
    for row in school_rows:
        school  = get_value(row, ["school", "name", "amk", "uas", "institution"])
        city    = get_value(row, ["city", "cities", "campus", "campuses", "location"])
        website = get_value(row, ["website", "url", "link"])

        if school and normalize(school) not in seen:
            seen.add(normalize(school))
            schools.append((school, city, website))

    if not schools:
        return "I could not find the AMK school list in the current CSV data."

    lines = ["Here are Finnish AMK / UAS schools found in the local knowledge bank:\n",
             "| School | City / Campus | Website |", "|---|---|---|"]
    for school, city, website in schools[:30]:
        lines.append(f"| {school} | {city or '-'} | {website or '-'} |")

    return "\n".join(lines)


def answer_from_rows(question, rows):
    q = normalize(question)
    if not rows:
        return ""

    # Topic headline
    for trigger, label in {
        "software":   "**software engineering / ICT**",
        "biomedical": "**biomedical laboratory science**",
        "nursing":    "**nursing / health care**",
        "business":   "**business studies**",
    }.items():
        if trigger in q:
            header = f"You want to study {label}.\n\n"
            break
    else:
        header = "Here are the best matches from the local AMK knowledge bank:\n\n"

    lines = [
        header,
        "| School | Programme / Field | City / Campus | Language | Details |",
        "|---|---|---|---|---|",
    ]

    for row in rows:
        school      = get_value(row, ["school", "name", "amk", "uas", "institution",
                                      "university", "university of applied sciences"])
        programme   = get_value(row, ["programme", "program", "degree", "field",
                                      "study field", "title", "keyword", "category"])
        city        = get_value(row, ["city", "cities", "campus", "campuses", "location"])
        language    = get_value(row, ["language", "teaching language"])
        description = get_value(row, ["description", "details", "summary", "answer", "note"])

        if len(description) > 120:
            description = description[:120] + "..."

        lines.append(
            f"| {school or '-'} | {programme or '-'} | {city or '-'} "
            f"| {language or '-'} | {description or '-'} |"
        )

    lines.append(
        "\n**Note:** This answer uses your local CSV/PDF knowledge bank. "
        "For final admission details, always check Studyinfo.fi or the official school website."
    )
    return "\n".join(lines)


def _best_pdf_snippet(text: str, keywords: list, window: int = 600) -> str:
    """
    Return the ~600-char window with the most keyword hits
    instead of always using the first 1 200 chars.
    """
    lower = text.lower()
    best_pos, best_hits = 0, 0

    for kw in keywords:
        idx = 0
        while True:
            pos = lower.find(kw, idx)
            if pos == -1:
                break
            hits = sum(1 for k in keywords if k in lower[pos: pos + window])
            if hits > best_hits:
                best_hits, best_pos = hits, pos
            idx = pos + 1

    # Fall back to start of document if no keyword found
    start = max(0, best_pos - 80)
    return text[start: start + window].strip()


def answer_from_pdf(question):
    keywords = get_keywords(question)
    pdfs = load_pdf_texts()

    scored = [
        (sum(1 for kw in keywords if kw in pdf["search_text"]), pdf)
        for pdf in pdfs
    ]
    scored = [(s, p) for s, p in scored if s > 0]
    if not scored:
        return ""

    scored.sort(key=lambda x: x[0], reverse=True)
    pdf = scored[0][1]

    # ← smarter snippet: finds the most relevant section, not just the top
    snippet = _best_pdf_snippet(pdf["text"], keywords)

    return (
        f"I found related information in **{pdf['file']}**.\n\n"
        f"{snippet}\n\n"
        "**Note:** This is an extract from the local PDF knowledge bank."
    )


def answer_question(question, *args, **kwargs):
    q = normalize(question)

    if "which amk schools" in q or "amk schools" in q or "schools are in finland" in q:
        return answer_school_list()

    rows = find_matching_rows(question)
    if rows:
        return answer_from_rows(question, rows)

    pdf_answer = answer_from_pdf(question)
    if pdf_answer:
        return pdf_answer

    return (
        "I could not find a clear answer from the current local AMK knowledge bank.\n\n"
        "Try asking in a simpler way, for example:\n\n"
        "- Which AMK schools offer software engineering?\n"
        "- Which AMK schools offer nursing?\n"
        "- Which AMK schools offer business studies?\n"
        "- How can I apply to AMK schools in Finland?\n\n"
        "You can also add more CSV or PDF files, then run:\n\n"
        "```powershell\n"
        "python -m src.data_pipeline\n"
        "```"
    )
