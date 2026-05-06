# MedQuery AI

RAG-powered medical document Q&A system. Upload PDFs, ask questions, get answers grounded in your documents with source citations and evaluation scores.

---

## Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| Backend     | FastAPI + Python                    |
| Vector DB   | ChromaDB (local, no Docker needed)  |
| Embeddings  | OpenAI text-embedding-3-small       |
| LLM         | GPT-4o-mini                         |
| Evaluation  | Custom (faithfulness + relevancy)   |
| Frontend    | Vanilla HTML / CSS / JS             |

---

## Setup (one time)

### 1. Create virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add your OpenAI API key

```bash
# Copy the example file
cp .env.example .env

# Open .env and replace the placeholder with your real key
OPENAI_API_KEY=sk-...your-key-here...
```

### 4. Download sample PDFs (optional)

```bash
python download_samples.py
```

---

## Run

```bash
python main.py
```

Open **http://127.0.0.1:8000** in your browser.

---

## How to use

1. **Upload PDFs** — drag & drop or click the upload zone in the sidebar
2. **Wait** — the system chunks and embeds the text (a few seconds per PDF)
3. **Ask questions** — type any question about your documents
4. **Read results** — each answer shows:
   - The answer (grounded in your documents only)
   - Source cards (which file, which page, match score)
   - RAG evaluation scores (Faithfulness, Answer Relevancy, Context Relevance)

---

## API endpoints

| Method | Endpoint                    | Description              |
|--------|-----------------------------|--------------------------|
| POST   | `/api/upload`               | Upload a PDF             |
| GET    | `/api/documents`            | List uploaded documents  |
| DELETE | `/api/documents/{filename}` | Remove a document        |
| POST   | `/api/query`                | Ask a question           |
| GET    | `/api/stats`                | Get chunk/document count |

---

## Project structure

```
medquery-ai/
├── src/
│   ├── ingestion.py    PDF loading, chunking, embedding, ChromaDB storage
│   ├── retrieval.py    Semantic search from ChromaDB
│   ├── generation.py   LLM answer generation (GPT-4o-mini)
│   └── evaluation.py   Faithfulness + relevancy scoring
├── static/
│   └── index.html      Frontend UI
├── data/pdfs/          Your uploaded PDFs
├── chroma_db/          Vector store (auto-created)
├── main.py             FastAPI application
├── config.py           Settings and constants
├── requirements.txt
├── .env                Your API key (do not commit)
└── download_samples.py Download free sample PDFs
```

---

## Evaluation metrics

| Metric             | What it measures                                          |
|--------------------|-----------------------------------------------------------|
| Faithfulness       | Are all claims in the answer supported by the context?    |
| Answer Relevancy   | Is the answer semantically related to the question?       |
| Context Relevance  | How relevant are the retrieved chunks to the question?    |
| Overall            | Weighted: 40% faithfulness + 35% relevancy + 25% context |

Score interpretation: ≥ 75% good · 50–74% acceptable · < 50% review needed
