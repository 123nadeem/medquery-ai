import uuid
from pypdf import PdfReader
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
import chromadb

from config import CHUNK_SIZE, CHUNK_OVERLAP, CHROMA_PATH, OPENAI_API_KEY, EMBEDDING_MODEL


# ── ChromaDB helpers ──────────────────────────────────────────────────────────

def get_collection():
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    ef = OpenAIEmbeddingFunction(
        api_key=OPENAI_API_KEY,
        model_name=EMBEDDING_MODEL
    )
    return client.get_or_create_collection(
        name="medquery",
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"}
    )


# ── Text splitter ─────────────────────────────────────────────────────────────

def _split(text: str) -> list[str]:
    if len(text) <= CHUNK_SIZE:
        return [text.strip()] if len(text.strip()) >= 50 else []

    chunks = []
    start  = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        if end < len(text):
            for sep in ["\n\n", "\n", ". ", " "]:
                idx = text.rfind(sep, start + CHUNK_SIZE // 2, end)
                if idx != -1:
                    end = idx + len(sep)
                    break
        chunk = text[start:end].strip()
        if len(chunk) >= 50:
            chunks.append(chunk)
        start = end - CHUNK_OVERLAP

    return chunks


# ── Public API ────────────────────────────────────────────────────────────────

def ingest_pdf(file_path: str, filename: str) -> dict:
    reader      = PdfReader(file_path)
    total_pages = len(reader.pages)

    docs, metas, ids = [], [], []

    for page_num, page in enumerate(reader.pages, 1):
        text = (page.extract_text() or "").strip()
        if not text:
            continue
        for chunk in _split(text):
            docs.append(chunk)
            metas.append({"filename": filename, "page": page_num, "total_pages": total_pages})
            ids.append(str(uuid.uuid4()))

    if not docs:
        return {"status": "error", "message": "No extractable text found. The PDF may be a scanned image."}

    col = get_collection()
    for i in range(0, len(docs), 50):
        col.add(documents=docs[i:i+50], metadatas=metas[i:i+50], ids=ids[i:i+50])

    return {"status": "success", "filename": filename, "chunks": len(docs), "pages": total_pages}


def list_documents() -> list:
    col = get_collection()
    if col.count() == 0:
        return []

    result = col.get(include=["metadatas"])
    docs   = {}
    for m in result["metadatas"]:
        fn = m["filename"]
        if fn not in docs:
            docs[fn] = {"filename": fn, "pages": m["total_pages"], "chunks": 0}
        docs[fn]["chunks"] += 1

    return list(docs.values())


def delete_document(filename: str) -> dict:
    col    = get_collection()
    result = col.get(where={"filename": filename})
    if not result["ids"]:
        return {"status": "error", "message": "Document not found"}
    col.delete(ids=result["ids"])
    return {"status": "success", "deleted_chunks": len(result["ids"])}


def get_stats() -> dict:
    col  = get_collection()
    docs = list_documents()
    return {"total_chunks": col.count(), "total_documents": len(docs)}
