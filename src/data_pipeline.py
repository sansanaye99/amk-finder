"""
data_pipeline.py
Run this whenever you add new CSV or PDF files:
    python -m src.data_pipeline
"""

import shutil
from pathlib import Path

import pandas as pd
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

from src.config import (
    EMBEDDING_MODEL, CHROMA_DIR,
    CSV_DATA_DIR, PDF_DATA_DIR,
    CHUNK_SIZE, CHUNK_OVERLAP,
)


# ── CSV ──────────────────────────────────────────────────────────────────────

def load_csv_documents() -> list[Document]:
    documents: list[Document] = []
    folder = Path(CSV_DATA_DIR)

    if not folder.exists():
        print(f"[pipeline] CSV folder not found: {folder}")
        return documents

    csv_files = list(folder.glob("*.csv"))
    print(f"[pipeline] Found {len(csv_files)} CSV file(s)")

    for csv_file in csv_files:
        print(f"[pipeline]   Reading {csv_file.name}")
        try:
            df = pd.read_csv(csv_file, encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(csv_file, encoding="latin1")

        for idx, row in df.iterrows():
            parts = [
                f"{col}: {row[col]}"
                for col in df.columns
                if pd.notna(row[col]) and str(row[col]).strip()
            ]
            text = "\n".join(parts)
            if text.strip():
                documents.append(Document(
                    page_content=text,
                    metadata={
                        "source": csv_file.name,
                        "type": "csv",
                        "row": idx,
                    },
                ))

    print(f"[pipeline] Loaded {len(documents)} CSV row(s)")
    return documents


# ── PDF ──────────────────────────────────────────────────────────────────────

def load_pdf_documents() -> list[Document]:
    documents: list[Document] = []
    folder = Path(PDF_DATA_DIR)

    if not folder.exists():
        print(f"[pipeline] PDF folder not found: {folder}")
        return documents

    pdf_files = list(folder.glob("*.pdf"))
    print(f"[pipeline] Found {len(pdf_files)} PDF file(s)")

    for pdf_file in pdf_files:
        print(f"[pipeline]   Reading {pdf_file.name}")
        loader = PyPDFLoader(str(pdf_file))
        pages  = loader.load()
        for page in pages:
            page.metadata["source"] = pdf_file.name
            page.metadata["type"]   = "pdf"
        documents.extend(pages)

    print(f"[pipeline] Loaded {len(documents)} PDF page(s)")
    return documents


# ── PIPELINE ─────────────────────────────────────────────────────────────────

def create_vector_database() -> None:
    print("[pipeline] Starting …")

    docs = load_csv_documents() + load_pdf_documents()

    if not docs:
        print("[pipeline] No documents found — add CSV/PDF files first.")
        return

    print(f"[pipeline] Total documents before splitting: {len(docs)}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    print(f"[pipeline] Created {len(chunks)} chunk(s)")

    chroma_path = Path(CHROMA_DIR)
    if chroma_path.exists():
        print("[pipeline] Removing old ChromaDB …")
        shutil.rmtree(chroma_path)

    print("[pipeline] Embedding and saving (this may take a minute) …")
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DIR,
    )

    print(f"[pipeline] ✓ Vector DB saved → {CHROMA_DIR}")


if __name__ == "__main__":
    create_vector_database()
