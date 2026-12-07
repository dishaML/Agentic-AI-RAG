"""Non-destructive local retrieval smoke test. Uses no NVIDIA requests."""
import uuid
from src.retrieval import chroma_client, index_chunks, hybrid_search


def main():
    name = "smoke_" + uuid.uuid4().hex
    chunks = [
        {"source":"synthetic.pdf","page":1,"text":"The coastal laboratory counts 37 sensors.","chunk_type":"fixed"},
        {"source":"synthetic.pdf","page":2,"text":"The art seminar studies classical portraits.","chunk_type":"fixed"},
    ]
    try:
        index_chunks(chunks, name)
        results = hybrid_search("How many sensors does the coastal laboratory count?", chunks, name)
        assert results and results[0]["page"] == 1, results
        print("PASS: correct top passage:", results[0]["text"])
    finally:
        if name in {c.name for c in chroma_client.list_collections()}:
            chroma_client.delete_collection(name)


if __name__ == "__main__":
    main()
