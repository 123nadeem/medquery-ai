import os
import shutil
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

from src.ingestion  import ingest_pdf, list_documents, delete_document, get_stats
from src.retrieval  import retrieve
from src.generation import generate_answer
from src.evaluation import run as evaluate

Path("./data/pdfs").mkdir(parents=True, exist_ok=True)
Path("./chroma_db").mkdir(parents=True, exist_ok=True)
Path("./static").mkdir(parents=True, exist_ok=True)

app = FastAPI(title="MedQuery AI", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

class QueryRequest(BaseModel):
    question: str

@app.get("/", response_class=HTMLResponse)
async def index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are accepted.")
    save_path = f"./data/pdfs/{file.filename}"
    with open(save_path, "wb") as out:
        shutil.copyfileobj(file.file, out)
    result = ingest_pdf(save_path, file.filename)
    if result["status"] == "error":
        os.remove(save_path)
        raise HTTPException(422, result["message"])
    return result

@app.get("/api/documents")
async def documents():
    return list_documents()

@app.delete("/api/documents/{filename:path}")
async def delete(filename: str):
    result = delete_document(filename)
    if result["status"] == "error":
        raise HTTPException(404, result["message"])
    return result

@app.post("/api/query")
async def query(req: QueryRequest):
    if not req.question.strip():
        raise HTTPException(400, "Question cannot be empty.")
    sources = retrieve(req.question)
    answer  = generate_answer(req.question, sources)
    scores  = evaluate(req.question, answer, sources)
    return {"answer": answer, "sources": sources, "evaluation": scores}

@app.get("/api/stats")
async def stats():
    return get_stats()

@app.get("/api/scan-folder")
async def scan_folder():
    pdf_dir  = Path("./data/pdfs")
    existing = {d["filename"] for d in list_documents()}
    files    = []
    for pdf in sorted(pdf_dir.glob("*.pdf")):
        files.append({
            "filename": pdf.name,
            "size_kb":  round(pdf.stat().st_size / 1024, 1),
            "loaded":   pdf.name in existing
        })
    return {"files": files}

@app.post("/api/load-folder")
async def load_folder():
    pdf_dir  = Path("./data/pdfs")
    existing = {d["filename"] for d in list_documents()}
    pdfs     = sorted(pdf_dir.glob("*.pdf"))
    if not pdfs:
        return {"results": [], "message": "No PDF files found in data/pdfs/"}
    results = []
    for pdf in pdfs:
        if pdf.name in existing:
            results.append({"filename": pdf.name, "status": "already_loaded"})
            continue
        r = ingest_pdf(str(pdf), pdf.name)
        results.append(r)
    return {"results": results}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)