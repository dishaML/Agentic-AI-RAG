import streamlit as st
from src.vision import interpret_image
from src.llm import ProviderError
st.title("Diagram & image interpretation")
st.caption("NVIDIA users: select model nvidia/nemotron-3-nano-omni-30b-a3b-reasoning in Add API key. This model passed a synthetic live diagram test.")
st.page_link("app.py",label="Back to assistant")
st.caption("Uses your selected vision-capable API model. This is visual interpretation, not verified document evidence.")
image=st.file_uploader("Diagram, chart or slide image",type=["png","jpg","jpeg"])
question=st.text_input("What should the model explain?",value="Describe the labels, relationships and main takeaway. Flag anything unclear.")
consent=st.checkbox("Send this image and question to my selected API provider")
if image:st.image(image,use_column_width=True)
if st.button("Interpret image",disabled=not (image and consent and st.session_state.get("personal_connection"))):
    try:
        with st.spinner("Interpreting…"):
            st.session_state.visual_answer=interpret_image(image.getvalue(),question,st.session_state.personal_connection)
    except (ValueError,ProviderError,OSError) as error:
        st.error(str(error))
if st.session_state.get("visual_answer"):st.write(st.session_state.visual_answer)
