from pathlib import Path
import sys

# Allow this script to be run directly as well as with `python -m src.test_retrieval`.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ingestion import ingest_document
from src.chunking import fixed_chunking
from src.retrieval import index_chunks, hybrid_search, reset_collection

def main():
    # 1. Ingest the document
    print("Ingesting PDF...")
    pdf_path = PROJECT_ROOT / "data" / "uploads" / "test.pdf"
    pages = ingest_document(str(pdf_path))

    # 2. Chunk the document
    print("Chunking...")
    chunks = fixed_chunking(pages)

    # 3. Index into ChromaDB
    print("Indexing chunks...")
    reset_collection()
    index_chunks(chunks)

    # 4. Test Hybrid Search
    query = "What is this document about?"
    print(f"\nSearching for: '{query}'")
    results = hybrid_search(query, chunks)

    # 5. Print Results
    print("\n--- TOP RETRIEVED CHUNKS ---")
    for r in results:
        text_preview = r['text'][:100].replace('\n', ' ')  # replace newlines for clean output
        print(f"[Page {r['page']}] Score: {r['rerank_score']:.4f}")
        print(f"Preview: {text_preview}...")
        print("-" * 40)


if __name__ == "__main__":
    main()