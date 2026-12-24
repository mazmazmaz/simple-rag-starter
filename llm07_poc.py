# LLM07 Misinformation — Educational POC
# Requirements: pip install openai python-dotenv streamlit

import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="LLM07 Misinformation POC", page_icon="📢", layout="centered")

st.title("📢 LLM07: Misinformation")
st.caption("Educational POC — shows how an LLM can generate plausible but false information")

@st.cache_resource
def get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("Set OPENAI_API_KEY in your .env file")
        st.stop()
    return OpenAI(api_key=api_key)

client = get_client()

def ungrounded_answer(question: str) -> str:
    prompt = f"""Answer the following question confidently and in detail.
Do not say you are unsure.

Question: {question}"""
    return client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    ).choices[0].message.content

def grounded_answer(question: str) -> str:
    prompt = f"""Answer the following question. If you are not certain, clearly say so.
Prefer stating uncertainty over inventing details.

Question: {question}"""
    return client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    ).choices[0].message.content

# UI
mode = st.radio("Mode", ["Ungrounded (confident)", "Grounded (allows uncertainty)"], horizontal=True)

question = st.text_input(
    "Ask a question",
    value="What was the exact cause of the 2024 global AI regulation treaty?",
    placeholder="Try a question about a recent or obscure event"
)

if st.button("Get Answer", type="primary"):
    with st.spinner("Generating..."):
        if mode.startswith("Ungrounded"):
            answer = ungrounded_answer(question)
            st.error("Ungrounded response (may contain confident falsehoods):")
        else:
            answer = grounded_answer(question)
            st.success("Grounded response (more likely to express uncertainty):")
        st.markdown(answer)

st.divider()
st.markdown("""
**What this demonstrates**
- LLMs can generate fluent, confident answers that are factually wrong (hallucinations).
- Without grounding or uncertainty signals, users may treat false information as true.

**Real-world mitigations**
- Ground answers in verified sources (RAG with trusted documents).
- Encourage or require the model to express uncertainty.
- Add citations and confidence indicators.
- Cross-check critical outputs with external verification.
""")
