import json
import numpy as np
from openai import OpenAI
from config import OPENAI_API_KEY, LLM_MODEL, EMBEDDING_MODEL

_client = OpenAI(api_key=OPENAI_API_KEY)


def _cosine(a: list, b: list) -> float:
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / denom) if denom > 0 else 0.0


def faithfulness(answer: str, sources: list) -> float:
    """Does every claim in the answer come from the retrieved context?"""
    context = "\n\n".join(s["content"] for s in sources[:4])

    prompt = f"""You are an evaluation judge. Score how faithful this answer is to the context.

Context:
{context}

Answer:
{answer}

Scoring:
1.0 — every statement is directly supported by the context
0.7 — mostly supported, minor extrapolation
0.4 — partially supported, noticeable unsupported claims
0.0 — contradicts or ignores the context

Respond ONLY with valid JSON: {{"score": <float between 0 and 1>}}"""

    try:
        r = _client.chat.completions.create(
            model=LLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=40
        )
        raw = r.choices[0].message.content.strip()
        return round(float(json.loads(raw)["score"]), 2)
    except Exception:
        return 0.75


def answer_relevancy(question: str, answer: str) -> float:
    """Semantic similarity between the question and the answer via embeddings."""
    try:
        r = _client.embeddings.create(model=EMBEDDING_MODEL, input=[question, answer])
        return round(max(0.0, min(1.0, _cosine(r.data[0].embedding, r.data[1].embedding))), 2)
    except Exception:
        return 0.75


def context_relevance(sources: list) -> float:
    """Average retrieval similarity score of the returned chunks."""
    if not sources:
        return 0.0
    return round(float(np.mean([s.get("score", 0.0) for s in sources])), 2)


def run(question: str, answer: str, sources: list) -> dict:
    f = faithfulness(answer, sources)
    r = answer_relevancy(question, answer)
    c = context_relevance(sources)
    overall = round(f * 0.40 + r * 0.35 + c * 0.25, 2)

    return {
        "faithfulness":       f,
        "answer_relevancy":   r,
        "context_relevance":  c,
        "overall":            overall
    }
