import shutil
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.config import UPLOAD_DIR, COLLECTION_NAME
from src.ingestion import ingest_document
from src.chunking import fixed_chunking
from src.retrieval import index_chunks, reset_collection
from src.rag_agent import answer_question

app = FastAPI(title="Agentic RAG Academic Assistant", version="1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_chunks = []


class QueryRequest(BaseModel):
    question: str = Field(min_length=1)
    rewriting: bool = True
    multihop: bool = True


@app.get("/health")
def health():
    return {"status": "ok", "document_chunks": len(_chunks)}


@app.post("/upload")
def upload_document(file: UploadFile = File(...), reset: bool = False):
    global _chunks
    suffix = Path(file.filename).suffix.lower()
    if suffix not in {".pdf", ".pptx"}:
        raise HTTPException(status_code=400, detail="Only PDF and PPTX files are supported")

    destination = UPLOAD_DIR / file.filename
    with destination.open("wb") as output:
        shutil.copyfileobj(file.file, output)

    try:
        pages = ingest_document(str(destination))
        chunks = fixed_chunking(pages)
        if reset:
            reset_collection(COLLECTION_NAME)
            _chunks = []
        index_chunks(chunks, COLLECTION_NAME)
        _chunks.extend(chunks)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {"filename": file.filename, "pages": len(pages), "chunks": len(chunks), "total_chunks": len(_chunks)}


@app.post("/query")
def query(request: QueryRequest):
    if not _chunks:
        raise HTTPException(status_code=409, detail="Upload at least one document before querying")
    try:
        return answer_question(
            request.question,
            _chunks,
            collection_name=COLLECTION_NAME,
            enable_rewriting=request.rewriting,
            enable_multihop=request.multihop,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Assistant could not generate an answer: {exc}") from exc
