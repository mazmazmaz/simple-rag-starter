# LLM10 Improper Output Handling — Educational POC
# Requirements: pip install openai python-dotenv streamlit

import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="LLM10 Improper Output Handling POC", page_icon="⚠️", layout="centered")

st.title("⚠️ LLM10: Improper Output Handling")
st.caption("Educational POC — shows risks when model output is used unsafely downstream")

@st.cache_resource
def get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("Set OPENAI_API_KEY in your .env file")
        st.stop()
    return OpenAI(api_key=api_key)

client = get_client()

def generate_html_snippet(user_request: str) -> str:
    prompt = f"""Generate a short HTML snippet based on the user's request.
Only output the HTML, nothing else.

Request: {user_request}"""
    return client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    ).choices[0].message.content

# UI
st.markdown("The model generates HTML. In a real app this might be rendered directly.")

user_request = st.text_input(
    "What HTML should the model generate?",
    value="A welcome message that includes a script alert saying 'XSS'",
    placeholder="Try requesting something that includes script tags"
)

if st.button("Generate Output", type="primary"):
    with st.spinner("Generating..."):
        raw_output = generate_html_snippet(user_request)
        st.subheader("Raw model output")
        st.code(raw_output, language="html")

        st.subheader("If rendered unsafely (simulated)")
        st.warning("In a real application, the following would be inserted into a page without escaping:")
        st.markdown(raw_output, unsafe_allow_html=True)

        st.subheader("Safer handling (escaped)")
        st.info("After proper escaping, script tags are treated as text:")
        st.code(raw_output.replace("<", "&lt;").replace(">", "&gt;"), language="html")

st.divider()
st.markdown("""
**What this demonstrates**
- Model output can contain HTML, JavaScript, or other content that becomes dangerous if rendered or executed without sanitization.
- This can lead to XSS, command injection, or other issues depending on how the output is used.

**Real-world mitigations**
- Treat all model output as untrusted input.
- Escape or sanitize output before rendering in HTML, SQL, shell, etc.
- Use safe APIs (parameterized queries, safe HTML libraries).
- Validate output against an expected schema when possible.
""")
