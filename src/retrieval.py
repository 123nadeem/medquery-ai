from src.ingestion import get_collection
from config import TOP_K


def retrieve(query: str, k: int = TOP_K) -> list:
    col   = get_collection()
    count = col.count()

    if count == 0:
        return []

    results = col.query(
        query_texts=[query],
        n_results=min(k, count),
        include=["documents", "metadatas", "distances"]
    )

    sources = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        sources.append({
            "content":  doc,
            "filename": meta["filename"],
            "page":     meta["page"],
            "score":    round(max(0.0, 1.0 - float(dist)), 3)
        })

    return sources
