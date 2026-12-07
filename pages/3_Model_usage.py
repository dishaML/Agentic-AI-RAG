import json
import streamlit as st
from src.accounting import estimate_cost

st.set_page_config(page_title="Model usage")
st.title("Model usage")
st.page_link("app.py",label="Back to assistant")
connection=st.session_state.get("personal_connection")
if not connection:
    st.info("Connect a provider first.");st.stop()
st.caption("Successful API responses in this session, including connection tests. Failed requests may still be billed by your provider. Rates below are your estimates, not a billing invoice.")
known=st.checkbox("I know my provider's current token prices")
a,b=st.columns(2)
input_price=a.number_input("Input USD per million tokens",min_value=0.0,value=0.0,disabled=not known)
output_price=b.number_input("Output USD per million tokens",min_value=0.0,value=0.0,disabled=not known)
rows=[dict(r,estimated_usd=estimate_cost(r,input_price if known else None,output_price if known else None)) for r in connection.usage]
st.dataframe(rows,use_container_width=True)
st.download_button("Export usage",json.dumps(rows,indent=2),file_name="model-usage.json")
st.caption("Blank token counts or cost mean unknown—not free. Cached-token and provider-specific fees are not modeled.")
