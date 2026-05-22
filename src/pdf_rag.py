from pathlib import Path

from langchain_chroma import Chroma
from langchain_ollama import ChatOllama, OllamaEmbeddings

from src.config import CHROMA_DIR, LLAMA_MODEL, EMBEDDING_MODEL


def get_vector_store():
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)

    return Chroma(
        persist_directory=str(CHROMA_DIR),
        embedding_function=embeddings,
        collection_name="pdf_knowledge",
    )


def get_llm():
    return ChatOllama(
        model=LLAMA_MODEL,
        temperature=0.2,
    )


def format_docs(docs):
    context_parts = []

    for i, doc in enumerate(docs, start=1):
        source_path = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page", "unknown")
        filename = Path(source_path).name

        context_parts.append(
            f"[PDF Source {i}: {filename}, page {page}]\n{doc.page_content}"
        )

    return "\n\n".join(context_parts)


def get_pdf_sources(docs):
    sources = []

    for doc in docs:
        source_path = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page", "unknown")
        filename = Path(source_path).name
        sources.append(f"{filename}, page {page}")

    return sorted(set(sources))


def answer_from_pdf(question: str):
    vector_store = get_vector_store()
    docs = vector_store.similarity_search(question, k=5)

    if not docs:
        return {
            "answer": "NOT_FOUND_IN_PDF",
            "sources": [],
            "context": "",
        }

    context = format_docs(docs)
    sources = get_pdf_sources(docs)

    prompt = f"""
You are a PDF RAG assistant.

Answer the user question using ONLY the PDF context below.

Rules:
1. If the answer is clearly found in the PDF context, answer simply.
2. If the answer is not found in the PDF context, reply exactly:
NOT_FOUND_IN_PDF
3. Do not invent information.
4. Keep the answer easy to understand.

PDF context:
{context}

User question:
{question}
"""

    llm = get_llm()
    response = llm.invoke(prompt)
    answer = response.content.strip()

    return {
        "answer": answer,
        "sources": sources,
        "context": context,
    }
