import streamlit as st
from src.pdf_evidence import evidence_page,extract_pdf
st.set_page_config(page_title="PDF evidence",layout="wide")
st.title("PDF evidence viewer")
st.page_link("app.py",label="Back to assistant")
st.caption("Open a source PDF locally, select its cited page and search the exact supporting passage. This does not send documents to an API.")
selection=st.session_state.get("evidence_selection",{})
saved=st.session_state.get("source_pdfs",{}).get(selection.get("source"))
if selection:st.info(f"Selected citation: {selection['source']} · page {selection['page']}")
pdf=st.file_uploader("Source PDF",type=["pdf"])
if pdf or saved:
    import pymupdf
    payload=pdf.getvalue() if pdf else saved
    with pymupdf.open(stream=payload,filetype="pdf") as doc:count=len(doc)
    page=st.number_input("Cited page",min_value=1,max_value=count,value=min(count,max(1,selection.get("page",1))))
    passage=st.text_area("Supporting passage to highlight",value=selection.get("passage",""))
    if st.button("Open evidence page") or saved:
        picture,hits=evidence_page(payload,page,passage)
        if passage and not hits:st.warning("No exact text match. The page is shown without a highlight; scanned pages require OCR.")
        st.image(picture,use_column_width=True)
        st.caption(f"Page {page} Â· {hits} matching regions")
    ocr=st.checkbox("OCR textless pages (requires Tesseract language data)")
    if st.button("Extract text and tables"):
        try:
            rows=extract_pdf(payload,ocr=ocr)
            for r in rows:
                with st.expander(f"Page {r['page']}"):
                    st.text(r["text"] or "No embedded text")
                    for t in r["tables"]:st.dataframe(t)
        except Exception:
            st.error("Extraction failed. For OCR, install Tesseract and configure its language-data directory. Damaged or encrypted PDFs may also fail.")
