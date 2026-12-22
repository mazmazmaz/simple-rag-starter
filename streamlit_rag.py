# Simple RAG with Streamlit UI + File Upload + OWASP Loader + Summaries
# Requirements: pip install openai python-dotenv streamlit pypdf requests beautifulsoup4

import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from typing import Tuple, List, Dict
from pypdf import PdfReader
import requests
from bs4 import BeautifulSoup

load_dotenv()

st.set_page_config(
    page_title="Simple RAG Demo",
    page_icon="📚",
    layout="centered"
)

st.title("📚 Simple RAG Demo")
st.caption("Ask questions or generate summaries from your documents")

@st.cache_resource
def get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("OPENAI_API_KEY not found. Please set it in your .env file.")
        st.stop()
    return OpenAI(api_key=api_key)

client = get_client()

def extract_text_from_pdf(file) -> str:
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def load_uploaded_files(uploaded_files) -> List[Dict]:
    documents = []
    for uploaded_file in uploaded_files:
        file_name = uploaded_file.name
        content = ""
        if file_name.lower().endswith(".pdf"):
            content = extract_text_from_pdf(uploaded_file)
        elif file_name.lower().endswith((".txt", ".md", ".markdown")):
            content = uploaded_file.read().decode("utf-8")
        else:
            st.warning(f"Skipped unsupported file: {file_name}")
            continue
        if content.strip():
            documents.append({"id": file_name, "text": content})
    return documents

def load_owasp_genai_resources() -> List[Dict]:
    url = "https://genai.owasp.org/resources/"
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        documents = []
        for heading in soup.find_all(["h3", "h4"]):
            title = heading.get_text(strip=True)
            if not title or len(title) < 10:
                continue
            desc = ""
            next_elem = heading.find_next_sibling()
            if next_elem:
                desc = next_elem.get_text(strip=True)[:1500]
            if title and (desc or any(kw in title for kw in ["Top 10", "Best Practices", "Security", "Agentic"])):
                full_text = f"{title}\n\n{desc}" if desc else title
                documents.append({"id": f"OWASP - {title[:80]}", "text": full_text})
        seen = set()
        unique_docs = []
        for doc in documents:
            if doc["id"] not in seen:
                seen.add(doc["id"])
                unique_docs.append(doc)
        return unique_docs[:25]
    except Exception as e:
        st.error(f"Failed to load OWASP resources: {e}")
        return []

@st.cache_data
def get_embedding(text: str):
    text = text[:8000]
    response = client.embeddings.create(model="text-embedding-3-small", input=text)
    return response.data[0].embedding

def build_doc_embeddings(documents: List[Dict]) -> List[Dict]:
    embeddings = []
    for doc in documents:
        embedding = get_embedding(doc["text"])
        embeddings.append({"id": doc["id"], "text": doc["text"], "embedding": embedding})
    return embeddings

def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(y * y for y in b) ** 0.5
    return dot / (norm_a * norm_b)

def retrieve(query: str, doc_embeddings: List[Dict], top_k: int = 3):
    query_embedding = get_embedding(query)
    scored = []
    for doc in doc_embeddings:
        score = cosine_similarity(query_embedding, doc["embedding"])
        scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored[:top_k]]

def generate_answer(question: str, doc_embeddings: List[Dict]) -> Tuple[str, List]:
    retrieved = retrieve(question, doc_embeddings)
    context = "\n\n".join([
        f"[Source: {doc['id']}]\n{doc['text'][:2000].strip()}"
        for doc in retrieved
    ])
    prompt = f"""You are a helpful assistant. Answer the user's question using only the context below.
If the answer is not in the context, say "I don't have enough information in the provided documents."

Context:
{context}

Question: {question}

Answer (include source references):"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )
    return response.choices[0].message.content, retrieved

def generate_summary(documents: List[Dict]) -> str:
    if not documents:
        return "No documents loaded."
    combined = "\n\n".join([
        f"Document: {doc['id']}\n{doc['text'][:3000]}"
        for doc in documents[:10]
    ])
    prompt = f"""Create a clear, structured summary of the following documents.
Focus on the main topics, key points, and important takeaways.
Use bullet points where helpful. Keep it concise but informative.

Documents:
{combined}

Summary:"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )
    return response.choices[0].message.content

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.header("Load Documents")

uploaded_files = st.sidebar.file_uploader(
    "Upload PDF, TXT, or Markdown files",
    type=["pdf", "txt", "md", "markdown"],
    accept_multiple_files=True
)

if st.sidebar.button("Load OWASP GenAI Resources"):
    with st.spinner("Fetching OWASP GenAI resources..."):
        owasp_docs = load_owasp_genai_resources()
        if owasp_docs:
            st.session_state.documents = owasp_docs
            st.session_state.doc_embeddings = build_doc_embeddings(owasp_docs)
            st.sidebar.success(f"Loaded {len(owasp_docs)} OWASP resources")
            st.session_state.messages = []

if uploaded_files:
    with st.spinner("Processing uploaded documents..."):
        new_docs = load_uploaded_files(uploaded_files)
        if new_docs:
            st.session_state.documents = new_docs
            st.session_state.doc_embeddings = build_doc_embeddings(new_docs)
            st.sidebar.success(f"Loaded {len(new_docs)} document(s)")
            st.session_state.messages = []

if "documents" not in st.session_state:
    st.session_state.documents = []
    st.session_state.doc_embeddings = []

if st.session_state.documents:
    st.sidebar.subheader("Loaded documents")
    for doc in st.session_state.documents[:10]:
        st.sidebar.caption(f"• {doc['id'][:60]}...")
    if len(st.session_state.documents) > 10:
        st.sidebar.caption(f"... and {len(st.session_state.documents) - 10} more")

    if st.sidebar.button("Generate Summary"):
        with st.spinner("Generating summary..."):
            summary = generate_summary(st.session_state.documents)
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"**Summary of loaded documents:**\n\n{summary}"
            })

# -----------------------------
# Chat UI
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if not st.session_state.doc_embeddings:
    st.info("👈 Upload documents or click **Load OWASP GenAI Resources** in the sidebar.")
else:
    if prompt := st.chat_input("Ask a question or request a summary..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                if any(word in prompt.lower() for word in ["summarize", "summary", "summarise", "overview"]):
                    answer = generate_summary(st.session_state.documents)
                    sources = []
                else:
                    answer, sources = generate_answer(prompt, st.session_state.doc_embeddings)
                
                st.markdown(answer)
                
                if sources:
                    with st.expander("📄 Sources used"):
                        for src in sources:
                            st.markdown(f"**{src['id']}**")
                            preview = src["text"].strip()[:400]
                            st.caption(preview + ("..." if len(src["text"]) > 400 else ""))
        
        st.session_state.messages.append({"role": "assistant", "content": answer})
