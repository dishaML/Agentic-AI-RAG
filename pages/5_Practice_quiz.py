import streamlit as st
from src.quizzes import generate_quiz
from src import local_workspace
from src.llm import ProviderError
st.title("Practice quiz")
st.page_link("pages/2_Research_and_study.py",label="Course workspaces")
courses=st.session_state.get("courses") or local_workspace.load()
if not courses:st.info("Save a course in Research & study first.");st.stop()
name=st.selectbox("Course",list(courses));course=courses[name]
if st.button("Generate source-linked quiz",disabled=not st.session_state.get("personal_connection")):
    try:
        course["quizzes"]=generate_quiz(course["chunks"],st.session_state.personal_connection.chat)
        local_workspace.save(courses)
    except (ValueError,ProviderError) as e:st.error(str(e))
missed=[]
for i,q in enumerate(course.get("quizzes",[])):
    st.subheader(q["question"])
    chosen=st.radio("Your answer",q["options"],key=f"{name}-{i}",index=None)
    if chosen is not None:
        correct=chosen==q["options"][q["correct"]]
        q["last_correct"]=correct
        if correct:st.success("Correct")
        else:st.warning("Review this source");missed.append(q)
        st.write(q["quote"]);st.caption(f"{q['source']} | page {q['page']}")
st.subheader("Targeted revision")
for q in missed:
    st.write(f"Re-read {q['source']}, page {q['page']}; explain the supporting quote in your own words, then retry tomorrow.")
st.caption("AI-generated questions: exact source quotes are checked automatically; semantic correctness still needs review.")
st.session_state.courses=courses
local_workspace.save(courses)
