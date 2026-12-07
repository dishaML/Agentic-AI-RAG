import streamlit as st
from src.llm import Connection, ProviderError
from src.providers import PROVIDERS

st.set_page_config(page_title="Add API key | Academic Assistant", page_icon="🔑")
st.title("Add API key")
st.write("Choose who answers your questions. Usage is charged to your provider account, subject to its limits.")
active=st.session_state.get("personal_connection")
if active:
    st.success(f"Connected: {active.provider} · {active.model}")
    if st.button("Disconnect and forget key"):
        del st.session_state["personal_connection"]
        st.rerun()
else:
    st.info("No provider connected in this session.")
provider=st.selectbox("API provider",list(PROVIDERS))
spec=PROVIDERS[provider]
st.subheader("1. Get your API key")
st.write(spec.steps)
st.link_button("Open provider console ↗",spec.console)
st.caption(spec.terms)
st.markdown(f"[Check current models, limits or pricing]({spec.details})")
st.subheader("2. Connect this session")
st.write("Your key passes through this app server and is held in session memory, not written to disk. Connect only on a host you trust. Disconnect to forget it here; revoke it in the provider console to invalidate it.")
st.caption("Testing sends one short prompt without documents. Later, answering may send several requests, including your question and retrieved passages. The previous connection stays active if a replacement fails.")
with st.form("connect_"+provider,clear_on_submit=True):
    model=st.text_input("Model ID",value=spec.model,key="model_"+provider)
    key=st.text_input("API key",type="password",key="secret_"+provider)
    submit=st.form_submit_button("Test and connect",type="primary")
if submit:
    if not key.strip() or not model.strip():
        st.error("Enter both the model ID and your API key.")
    else:
        conn=Connection(provider,model.strip(),key.strip())
        try:
            with st.spinner("Checking your key and model…"):
                conn.chat([{"role":"user","content":"Reply with OK."}])
        except ProviderError as err:
            st.error(str(err))
        else:
            st.session_state.personal_connection=conn
            st.rerun()
st.markdown("[Return to academic assistant](../)")

