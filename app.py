from pathlib import Path
import streamlit as st

from src.config import UPLOAD_DIR, COLLECTION_NAME
from src.ingestion import ingest_document
from src.chunking import fixed_chunking, semantic_chunking, hierarchical_chunking
from src.retrieval import index_chunks, reset_collection
from src.rag_agent import answer_question

st.set_page_config(page_title="Agentic RAG Academic Assistant", layout="wide")
st.title("Agentic RAG Academic Assistant")

if "chunks" not in st.session_state:
    st.session_state.chunks = []

with st.sidebar:
    st.header("Documents")
    uploaded = st.file_uploader("Upload PDF or PPTX", type=["pdf", "pptx"], accept_multiple_files=True)
    strategy = st.selectbox("Chunking strategy", ["Fixed", "Semantic", "Hierarchical"])
    if st.button("Index documents", type="primary"):
        if not uploaded:
            st.warning("Choose at least one document.")
        else:
            reset_collection(COLLECTION_NAME)
            all_chunks = []
            for file in uploaded:
                destination = UPLOAD_DIR / file.name
                destination.write_bytes(file.getvalue())
                pages = ingest_document(str(destination))
                if strategy == "Fixed":
                    chunks = fixed_chunking(pages)
                elif strategy == "Semantic":
                    chunks = semantic_chunking(pages)
                else:
                    chunks = hierarchical_chunking(pages)
                all_chunks.extend(chunks)
            if all_chunks:
                index_chunks(all_chunks, COLLECTION_NAME)
                st.session_state.chunks = all_chunks
                st.success(f"Indexed {len(all_chunks)} chunks with {strategy.lower()} chunking.")

question = st.chat_input("Ask a question about the uploaded documents")
if question:
    if not st.session_state.chunks:
        st.error("Upload and index documents first.")
    else:
        with st.spinner("Retrieving and checking evidence..."):
            result = answer_question(question, st.session_state.chunks, COLLECTION_NAME)
        st.markdown(result["answer"])
        st.caption(f"Question type: {result['question_type']}")
        if result["citations"]:
            with st.expander("View citations"):
                for i, citation in enumerate(result["citations"], start=1):
                    st.markdown(f"**[{i}] {citation['source']} - Page/slide {citation['page']}**")
                    st.write(citation["passage"])
