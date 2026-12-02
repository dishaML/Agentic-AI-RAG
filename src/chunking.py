import re
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.config import CHUNK_SIZE, CHUNK_OVERLAP

def fixed_chunking(pages_data):
    """Strategy 1: Fixed-size chunking using LangChain."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    chunks = []
    for page in pages_data:
        texts = splitter.split_text(page["text"])
        for text in texts:
            chunks.append({
                "text": text,
                "source": page["source"],
                "page": page["page"],
                "chunk_type": "fixed"
            })
    return chunks

def semantic_chunking(pages_data, max_chars=800):
    """Strategy 2: Simple semantic chunking based on paragraph breaks."""
    chunks = []
    for page in pages_data:
        paragraphs = re.split(r'\n\n|\. ', page["text"])
        current_chunk = ""
        for p in paragraphs:
            if len(current_chunk) + len(p) < max_chars:
                current_chunk += p.strip() + ". "
            else:
                if current_chunk.strip():
                    chunks.append({
                        "text": current_chunk.strip(),
                        "source": page["source"],
                        "page": page["page"],
                        "chunk_type": "semantic"
                    })
                current_chunk = p.strip() + ". "
        if current_chunk.strip():
            chunks.append({
                "text": current_chunk.strip(),
                "source": page["source"],
                "page": page["page"],
                "chunk_type": "semantic"
            })
    return chunks

def hierarchical_chunking(pages_data):
    """Strategy 3: Page-level parents with fixed-size child chunks."""
    child_chunks = []
    for page in pages_data:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )
        for text in splitter.split_text(page["text"]):
            child_chunks.append({
                "text": text,
                "source": page["source"],
                "page": page["page"],
                "chunk_type": "hierarchical",
                "parent_text": page["text"]
            })
    return child_chunks