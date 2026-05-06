from openai import OpenAI
from config import OPENAI_API_KEY, LLM_MODEL

_client = OpenAI(api_key=OPENAI_API_KEY)

_SYSTEM = """You are MedQuery AI — a precise, professional medical document assistant.

STRICT RULES:
- Answer ONLY from the provided document context. Never use outside knowledge.
- If the answer is not in the context, say exactly: "The uploaded documents do not contain enough information to answer this question."
- Structure your answer clearly. Use bullet points or numbered steps when appropriate.
- When the context supports it, mention which document and page the information comes from.
- Be concise but complete. Avoid repeating the question."""


def generate_answer(question: str, sources: list) -> str:
    if not sources:
        return "No documents have been uploaded yet. Please upload medical PDFs using the sidebar."

    context = "\n\n---\n\n".join([
        f"[{s['filename']} — Page {s['page']}]\n{s['content']}"
        for s in sources
    ])

    response = _client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": _SYSTEM},
            {"role": "user",   "content": f"Document context:\n\n{context}\n\nQuestion: {question}"}
        ],
        temperature=0.1,
        max_tokens=1000
    )

    return response.choices[0].message.content.strip()
