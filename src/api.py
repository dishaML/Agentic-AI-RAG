from tempfile import TemporaryDirectory
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.config import UPLOAD_DIR, COLLECTION_NAME
from src.ingestion import ingest_document
from src.chunking import fixed_chunking
from src.retrieval import index_chunks, reset_collection, load_chunks, get_or_create_collection
from src.rag_agent import answer_question

app = FastAPI(title="Agentic RAG Academic Assistant", version="1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)



class QueryRequest(BaseModel):
    question: str = Field(min_length=1)
    rewriting: bool = True
    multihop: bool = True


@app.get("/readiness")
def readiness():
    return {"ready": True, "collection": COLLECTION_NAME}


@app.get("/health")
def health():
    return {"status": "ok", "document_chunks": get_or_create_collection(COLLECTION_NAME).count()}


@app.post("/upload")
def upload_document(file: UploadFile = File(...), reset: bool = False):
    name = Path(file.filename or "").name
    suffix = Path(name).suffix.lower()
    if suffix not in {".pdf", ".pptx"}:
        raise HTTPException(status_code=400, detail="Only PDF and PPTX files are supported")

    payload = file.file.read(20 * 1024 * 1024 + 1)
    if len(payload) > 20 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Maximum file size is 20 MiB")
    try:
        with TemporaryDirectory(dir=UPLOAD_DIR) as tmp:
            destination = Path(tmp) / ("document" + suffix)
            destination.write_bytes(payload)
            pages = ingest_document(str(destination))
        for page in pages:
            page["source"] = name
        chunks = fixed_chunking(pages)
        if not chunks:
            raise ValueError("No extractable text found.")
        if reset:
            reset_collection(COLLECTION_NAME)
        index_chunks(chunks, COLLECTION_NAME)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {"filename": name, "pages": len(pages), "chunks": len(chunks), "total_chunks": get_or_create_collection(COLLECTION_NAME).count()}


@app.post("/query")
def query(request: QueryRequest):
    chunks = load_chunks(COLLECTION_NAME)
    if not chunks:
        raise HTTPException(status_code=409, detail="Upload at least one document before querying")
    try:
        return answer_question(
            request.question,
            chunks,
            collection_name=COLLECTION_NAME,
            enable_rewriting=request.rewriting,
            enable_multihop=request.multihop,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Assistant could not generate an answer: {exc}") from exc
