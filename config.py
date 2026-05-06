import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY  = os.getenv("OPENAI_API_KEY", "")
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL       = "gpt-4o-mini"
CHUNK_SIZE      = 800
CHUNK_OVERLAP   = 120
TOP_K           = 5
CHROMA_PATH     = "./chroma_db"
UPLOAD_DIR      = "./data/pdfs"

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set. Please add it to your .env file.")
