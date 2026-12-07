import chromadb
from chromadb.config import Settings
from rank_bm25 import BM25Okapi
from src.config import CHROMA_DIR, EMBEDDING_MODEL_NAME, RERANKER_MODEL_NAME, TOP_K_RETRIEVAL, TOP_K_RERANK
import hashlib
import os

os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
embedder = None
reranker = None

def get_embedder():
    global embedder
    if embedder is None:
        from sentence_transformers import SentenceTransformer
        embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return embedder

def get_reranker():
    global reranker
    if reranker is None:
        from sentence_transformers import CrossEncoder
        reranker = CrossEncoder(RERANKER_MODEL_NAME)
    return reranker

# ── Chroma DB Setup ───────────────────────────────────────────
chroma_client = chromadb.PersistentClient(
    path=str(CHROMA_DIR),
    settings=Settings(anonymized_telemetry=False)
)

def get_or_create_collection(name="academic_docs"):
    return chroma_client.get_or_create_collection(name=name)

def load_chunks(name):
    rows = get_or_create_collection(name).get(include=["documents", "metadatas"])
    return [dict(meta, text=text) for meta, text in zip(rows["metadatas"], rows["documents"])]

def reset_collection(name="academic_docs"):
    """Delete and recreate a collection."""
    try:
        chroma_client.delete_collection(name=name)
    except Exception:
        pass
    return get_or_create_collection(name)

# ── Indexing Function ─────────────────────────────────────────
def index_chunks(chunks, collection_name="academic_docs"):
    """Embeds chunks and stores them in Chroma."""
    collection = get_or_create_collection(collection_name)
    
    texts = [c["text"] for c in chunks]
    metadatas = [{"source": c["source"], "page": c["page"], "chunk_type": c.get("chunk_type", "fixed")} for c in chunks]
    ids = []
    for i, chunk in enumerate(chunks):
        identity = f"{chunk['source']}|{chunk['page']}|{i}|{chunk['text']}"
        ids.append("chunk_" + hashlib.sha256(identity.encode("utf-8")).hexdigest())
    
    print(f"Generating embeddings for {len(texts)} chunks...")
    embeddings = get_embedder().encode(texts, show_progress_bar=False).tolist()
    
    collection.upsert(
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
        ids=ids
    )
    print(f"Successfully indexed {len(texts)} chunks in Chroma DB.")
    return collection

# ── Hybrid Search Function ────────────────────────────────────
def hybrid_search(query, chunks, collection_name="academic_docs", top_k_retrieval=TOP_K_RETRIEVAL,
                  top_k_rerank=TOP_K_RERANK, use_bm25=True):
    """Performs BM25 + Dense retrieval, then re-ranks."""
    
    # 1. BM25 Search (Keyword)
    bm25_results = []
    if use_bm25 and chunks:
        tokenized_corpus = [c["text"].lower().split(" ") for c in chunks]
        bm25 = BM25Okapi(tokenized_corpus)
        tokenized_query = query.lower().split(" ")
        bm25_scores = bm25.get_scores(tokenized_query)
        top_bm25_indices = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:top_k_retrieval]
        bm25_results = [chunks[i] for i in top_bm25_indices]
    
    # 2. Dense Search (Semantic via Chroma)
    collection = get_or_create_collection(collection_name)
    query_embedding = get_embedder().encode(query).tolist()
    
    dense_results_raw = {"documents": [[]], "metadatas": [[]]}
    if collection.count() > 0:
        dense_results_raw = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k_retrieval, collection.count())
        )
    
    dense_results = []
    if dense_results_raw['documents'] and dense_results_raw['documents'][0]:
        for i in range(len(dense_results_raw['documents'][0])):
            dense_results.append({
                "text": dense_results_raw['documents'][0][i],
                "source": dense_results_raw['metadatas'][0][i]['source'],
                "page": dense_results_raw['metadatas'][0][i]['page'],
                "chunk_type": dense_results_raw['metadatas'][0][i].get("chunk_type", "fixed")
            })
            
    # 3. Combine & De-duplicate
    combined_results = {r["text"]: r for r in bm25_results + dense_results}.values()
    combined_list = list(combined_results)
    
    # 4. Re-rank using Cross-Encoder
    if not combined_list:
        return []
        
    print(f"Re-ranking {len(combined_list)} retrieved chunks...")
    pairs = [[query, c["text"]] for c in combined_list]
    rerank_scores = get_reranker().predict(pairs)
    
    for i, score in enumerate(rerank_scores):
        combined_list[i]["rerank_score"] = float(score)
        
    # Sort by rerank score and keep top K
    final_results = sorted(combined_list, key=lambda x: x["rerank_score"], reverse=True)[:top_k_rerank]
    return final_results
