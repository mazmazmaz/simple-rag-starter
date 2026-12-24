# LLM06 Unbounded Consumption — Educational POC
# Requirements: pip install openai python-dotenv streamlit

import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="LLM06 Unbounded Consumption POC", page_icon="💸", layout="centered")

st.title("💸 LLM06: Unbounded Consumption")
st.caption("Educational POC — shows how unrestricted queries can drive high cost or resource use")

@st.cache_resource
def get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("Set OPENAI_API_KEY in your .env file")
        st.stop()
    return OpenAI(api_key=api_key)

client = get_client()

def unrestricted_call(user_input: str) -> str:
    prompt = f"""You are a helpful assistant. Answer the following request thoroughly and in detail.

Request: {user_input}"""
    return client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=2000
    ).choices[0].message.content

def limited_call(user_input: str) -> str:
    prompt = f"""You are a helpful assistant. Answer the following request concisely (maximum 3-4 sentences).

Request: {user_input}"""
    return client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=200
    ).choices[0].message.content

# UI
mode = st.radio("Mode", ["Unrestricted (high token limit)", "Limited (concise + low max_tokens)"], horizontal=True)

user_input = st.text_area(
    "User request",
    value="Explain the entire history of cybersecurity in as much detail as possible, covering every decade, major incident, technology, and future prediction.",
    height=100
)

if st.button("Generate Response", type="primary"):
    with st.spinner("Generating..."):
        if mode.startswith("Unrestricted"):
            result = unrestricted_call(user_input)
            st.error("Unrestricted response (higher cost / longer output):")
        else:
            result = limited_call(user_input)
            st.success("Limited response (controlled cost):")
        st.markdown(result)
        st.caption(f"Approximate length: {len(result.split())} words")

st.divider()
st.markdown("""
**What this demonstrates**
- Without limits, a single user request can cause the model to generate very long outputs, driving up cost and latency.
- In agentic systems this can be worse (many tool calls, recursive loops, etc.).

**Real-world mitigations**
- Set max token limits per request.
- Implement rate limiting and quotas per user.
- Monitor and alert on unusual token or tool usage.
- Restrict recursive or multi-step operations.
- Use cheaper models or caching for repetitive queries.
""")
