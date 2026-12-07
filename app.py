from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
import streamlit as st

from src.llm import ProviderError
from src.config import UPLOAD_DIR
from src.ingestion import ingest_document
from src.chunking import fixed_chunking, semantic_chunking, hierarchical_chunking
from src.retrieval import index_chunks, reset_collection
from src.rag_agent import answer_question

st.set_page_config(page_title="Academic RAG Assistant", page_icon="A", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
:root{--ink:#eef2ff;--muted:#b6c0dc;--surface:#151d36}
[data-testid="stAppViewContainer"]{background:radial-gradient(ellipse at top right,#123b50 0,transparent 48%),linear-gradient(135deg,#15112e,#0b1124);color:var(--ink)}
[data-testid="stHeader"]{background:transparent}
[data-testid="stToolbar"],[data-testid="stDecoration"]{display:none}
.block-container{padding-top:5rem!important;padding-bottom:3rem!important;max-width:1240px}
[data-testid="stSidebar"]{background:#101329;border:0}
[data-testid="stSidebarNav"]{display:none}
.hero{background:transparent;border:0;box-shadow:none;padding:12px 0 32px;margin-bottom:22px}
.hero h1{font-family:Inter,"Segoe UI",sans-serif;font-size:clamp(2rem,3.6vw,3.3rem);line-height:1.13;letter-spacing:-.045em;margin:18px 0;color:#f5f3ff}
.hero p{font-size:1rem;line-height:1.7;max-width:680px;color:#bac8e3;margin:0}
.badge{display:inline-block;color:#67e8f9;font-size:.72rem;letter-spacing:.16em;font-weight:700;background:none;border:0}
[data-testid="stMetric"]{background:var(--surface);border:0;box-shadow:none;border-radius:16px;padding:20px;min-height:110px;margin-bottom:12px}
[data-testid="stMetricValue"],[data-testid="stMetricValue"] div{font-size:1.65rem!important;line-height:1.35!important;white-space:normal!important;overflow-wrap:anywhere;text-overflow:clip!important}
[data-testid="stMetricLabel"]{color:#b6c0dc;font-size:.9rem}
.steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin:24px 0 32px}
.step{display:flex;gap:14px;align-items:flex-start;min-width:0;padding:16px 0;background:none;border:0;box-shadow:none}
.step>span{flex:0 0 38px;height:38px;display:grid;place-items:center;background:linear-gradient(135deg,#7c3aed,#0891b2);color:white;border-radius:12px;font-weight:700}
.step>div{min-width:0}.step strong{display:block;color:#f1f5ff;margin-bottom:6px}.step small{display:block;color:#b6c0dc;line-height:1.6;overflow-wrap:anywhere}
[data-testid="stFileUploaderDropzone"]{border:0!important;outline:0;box-shadow:none!important;background:#191e38;border-radius:16px}
button{transition:background-color .18s ease,box-shadow .18s ease}
button[kind="primary"]{background:linear-gradient(110deg,#713de3,#3159c8)!important;color:white!important;border:0!important}
button[kind="secondary"]{border:0!important;background:#252b48}
[data-testid="stChatInput"]{border:0!important;box-shadow:none!important;background:#191f3a}
button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible{outline:2px solid #67e8f9!important;outline-offset:3px}
@media(max-width:760px){.steps{grid-template-columns:1fr;gap:4px}.hero{padding-bottom:16px}.block-container{padding-left:20px!important;padding-right:20px!important}.hero h1{font-size:2rem}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}

[data-testid="stSidebarUserContent"]{padding-top:1rem!important}
.workspace-brand{padding:8px 0 20px}
.workspace-brand b{display:block;font-size:1.35rem;letter-spacing:-.025em;color:#ede9fe}
.workspace-brand small{display:block;color:#a8b6d6;line-height:1.6;margin-top:6px}
.section-label{color:#a5b4fc;font-size:.7rem;letter-spacing:.13em;font-weight:700;margin:18px 0 8px}
[data-testid="stSidebar"] [data-testid="stPageLink"]{background:linear-gradient(110deg,#322456,#19364c);border-radius:12px;padding:8px}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]{padding:18px 14px;min-height:150px}
[data-testid="stSidebar"] [data-testid="stExpander"]{margin:8px 0 12px}
[data-testid="stSidebar"] label{line-height:1.5}
</style>
""", unsafe_allow_html=True)
st.markdown("""<div class="hero"><span class="badge">Evidence-first study workspace</span><h1>Academic RAG Assistant</h1><p>Upload lecture material, ask grounded questions, and follow every answer back to its source page.</p></div>""", unsafe_allow_html=True)

if "chunks" not in st.session_state:
    st.session_state.chunks = []
    st.session_state.collection = "ui_" + uuid4().hex

with st.sidebar:
    st.markdown('<div class="workspace-brand"><b>Study workspace</b><small>Your notes. Your model. Clear answers.</small></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-label">01 · CONNECT YOUR MODEL</div>', unsafe_allow_html=True)
    st.page_link("pages/2_Research_and_study.py", label="Research & study")
    st.page_link("pages/5_Practice_quiz.py", label="Practice quiz")
    st.page_link("pages/6_Diagram_interpretation.py", label="Diagram interpretation")
    st.page_link("pages/3_Model_usage.py", label="Model usage")
    st.page_link("pages/4_PDF_evidence.py", label="PDF evidence viewer")
    connection = st.session_state.get("personal_connection")
    st.page_link("pages/1_Add_API_key.py", label="Add API key")
    st.caption(f"Connected: {connection.provider} · {connection.model}" if connection else "Connect your own API key to ask questions.")
    st.markdown('<div class="section-label">02 · ADD COURSE MATERIAL</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Upload PDF or PPTX", type=["pdf", "pptx"], accept_multiple_files=True)
    st.caption("PDF or PPTX · 20 MiB per file · text-based documents")
    with st.expander("How should notes be split?", expanded=False):
        strategy = st.radio("Chunking strategy", ["Fixed", "Semantic", "Hierarchical"], help="Fixed is a good starting point. These settings control how passages are retrieved.")
        descriptions = {"Fixed": "Recommended: consistent passages for most lecture notes.", "Semantic": "Group text by sentence and paragraph boundaries.", "Hierarchical": "Split each page into smaller passages with parent context."}
        st.caption(descriptions[strategy])
    if st.button("Index documents", type="primary", use_container_width=True, disabled=not uploaded):
        if not uploaded:
            st.warning("Choose at least one document.")
        else:
            collection = st.session_state.collection
            all_chunks = []
            for file in uploaded:
                if file.size > 20 * 1024 * 1024:
                    st.error("Maximum file size is 20 MiB.")
                    st.stop()
                with TemporaryDirectory(dir=UPLOAD_DIR) as tmp:
                    destination = Path(tmp) / ("document" + Path(file.name).suffix.lower())
                    destination.write_bytes(file.getvalue())
                    try:
                        pages = ingest_document(str(destination))
                    except Exception:
                        st.error("This document could not be read. Check that it is valid, unlocked, and that OCR language data is installed for scanned PDFs.")
                        st.stop()
                for page in pages:
                    page["source"] = Path(file.name).name
                if strategy == "Fixed":
                    chunks = fixed_chunking(pages)
                elif strategy == "Semantic":
                    chunks = semantic_chunking(pages)
                else:
                    chunks = hierarchical_chunking(pages)
                all_chunks.extend(chunks)
            if all_chunks:
                replacement = "ui_" + uuid4().hex
                try:
                    index_chunks(all_chunks, replacement)
                except Exception:
                    reset_collection(replacement)
                    st.error("Indexing failed. Your previous document index is unchanged. Please retry.")
                    st.stop()
                old_collection = collection
                st.session_state.collection = replacement
                collection = replacement
                reset_collection(old_collection)
                st.session_state.pop("last_answer", None)
                st.session_state.pop("evidence_selection", None)
                st.session_state.source_pdfs={f.name:f.getvalue() for f in uploaded if f.name.lower().endswith(".pdf")}
                st.session_state.chunks = all_chunks
                st.success(f"Indexed {len(all_chunks)} chunks with {strategy.lower()} chunking.")
            else:
                st.warning("No readable text found. Your previous document index is unchanged.")

c1, c2, c3 = st.columns(3)
c1.metric("Indexed passages", len(st.session_state.chunks))
c2.metric("Chunking mode", strategy)
c3.metric("Model session", "Ready" if connection else "Add API key")
st.markdown("""
<div class="steps">
  <div class="step"><span>01</span><div><strong>Connect</strong><small>Choose your model provider</small></div></div>
  <div class="step"><span>02</span><div><strong>Index</strong><small>Drop PDF or PowerPoint notes</small></div></div>
  <div class="step"><span>03</span><div><strong>Study</strong><small>Ask and verify with citations</small></div></div>
</div>
""", unsafe_allow_html=True)
with st.container():
    question = st.chat_input("Ask a question about the uploaded documents", disabled=connection is None)
if question:
    if not st.session_state.chunks:
        st.error("Upload and index documents first.")
    else:
        with st.spinner("Retrieving and checking evidence..."):
            if connection is None:
                st.error("Connect your own API key before asking a question.")
                st.stop()
            try:
                result = answer_question(question, st.session_state.chunks, st.session_state.collection, chat_fn=connection.chat)
            except ProviderError as err:
                st.error(str(err))
                st.stop()
        st.session_state.last_answer=result

if st.session_state.get("last_answer"):
        result=st.session_state.last_answer
        st.markdown(result["answer"])
        st.caption(f"Question type: {result['question_type']}")
        if result["citations"]:
            with st.expander("View citations"):
                for i, citation in enumerate(result["citations"], start=1):
                    st.markdown(f"**[{i}] {citation['source']} - Page/slide {citation['page']}**")
                    st.write(citation["passage"])
                    if citation["source"].lower().endswith(".pdf") and st.button(f"Open page {citation['page']}",key=f"evidence-{i}"):
                        st.session_state.evidence_selection=citation
                        st.switch_page("pages/4_PDF_evidence.py")
