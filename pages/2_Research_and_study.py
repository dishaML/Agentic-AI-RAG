"""Session-only advanced prototype workspace."""
from datetime import date
from uuid import uuid4
import json
import streamlit as st
from src.study_tools import research,make_cards,review
from src.retrieval import hybrid_search,chroma_client,index_chunks
from src.llm import ProviderError
from src import local_workspace

st.set_page_config(page_title="Research & study",layout="wide")
st.title("Research & study")
st.caption("Single-user local workspaces save on this computer. Anyone using this local app can access them. On Render, workspaces remain session-only.")
st.page_link("app.py",label="Back to documents")
if "courses" not in st.session_state: st.session_state.courses=local_workspace.load()
name=st.text_input("Course / subject")
semester=st.text_input("Semester",value="Current")
if st.button("Save current document index as a course",disabled=not st.session_state.get("chunks")):
    if name.strip():
        key=name.strip()+" · "+semester.strip()
        if key in st.session_state.courses:
            st.error("That course already exists. Choose another name.")
        else:
            collection="course_"+uuid4().hex
            with st.spinner("Creating an independent course index…"):
                index_chunks(st.session_state.chunks,collection)
            st.session_state.courses[key]={"chunks":list(st.session_state.chunks),"collection":collection,"messages":[],"cards":make_cards(st.session_state.chunks)}
    else:st.error("Enter a course name.")
if not st.session_state.courses:
    st.info("Upload and index documents on the main page, then save a course here.")
    st.stop()
selected=st.selectbox("Your courses",list(st.session_state.courses))
course=st.session_state.courses[selected]
tabs=st.tabs(["Research","Flashcards & revision","Export & remove"])
with tabs[0]:
    st.caption("Subquestions → evidence retrieval → cited synthesis → support check. Source conflicts are model-assessed, not independently proven.")
    q=st.text_input("Research question")
    followup=st.checkbox("Include previous question as context",value=True)
    if st.button("Research",disabled=not st.session_state.get("personal_connection")):
        if q.strip():
            question=q
            if followup and course["messages"]: question="Previous question: "+course["messages"][-1]["question"]+"\nFollow-up: "+q
            try:
                with st.spinner("Researching source material…"):
                    result=research(question,course["chunks"],course["collection"],st.session_state.personal_connection.chat,hybrid_search)
                course["messages"].append({"question":q,"result":result})
            except ProviderError as e:st.error(str(e))
    for entry in course["messages"]:
        st.subheader(entry["question"])
        st.write(entry["result"]["answer"])
        with st.expander("Actions and source passages"):
            st.json(entry["result"]["actions"])
            for c in entry["result"]["citations"]:
                st.markdown(f"**{c['source']} — page/slide {c['page']}**")
                st.write(c["passage"])
with tabs[1]:
    st.caption("Extractive fill-in-the-blank practice, grounded directly in passages. Reviews are self-graded.")
    due=[(i,c) for i,c in enumerate(course["cards"]) if c["due"]<=date.today().isoformat()]
    st.metric("Due today",len(due))
    for i,c in due:
        st.write(c["question"])
        with st.expander(f"Reveal answer · card {i+1}"):
            st.write(c["answer"])
            st.caption(f"{c['source']} · page/slide {c['page']}")
            a,b=st.columns(2)
            if a.button("Got it",key=f"{selected}-{i}-yes"):
                course["cards"][i]=review(c,True);local_workspace.save(st.session_state.courses);st.rerun()
            if b.button("Review again",key=f"{selected}-{i}-no"):
                course["cards"][i]=review(c,False);local_workspace.save(st.session_state.courses);st.rerun()
    st.subheader("Revision plan")
    st.dataframe([{"source":c["source"],"page":c["page"],"next_review":c["due"],"missed":c["misses"]} for c in course["cards"]],use_container_width=True)
with tabs[2]:
    st.download_button("Export course notes and reviews",json.dumps(course,indent=2),file_name="course-study.json",mime="application/json")
    confirm=st.checkbox("Remove this course, its history and its indexed passages")
    if st.button("Remove course",disabled=not confirm):
        if any(v["collection"]==course["collection"] for k,v in st.session_state.courses.items() if k!=selected):
            st.error("Another saved course shares this index. Remove that course first or create separate indexes.")
        else:
            chroma_client.delete_collection(course["collection"])
            if st.session_state.get("collection")==course["collection"]:
                st.session_state.chunks=[]
                st.session_state.collection="ui_"+uuid4().hex
            del st.session_state.courses[selected]
            local_workspace.save(st.session_state.courses)
            st.rerun()


local_workspace.save(st.session_state.courses)
