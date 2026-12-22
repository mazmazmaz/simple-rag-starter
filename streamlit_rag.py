# Simple RAG — Reference Lookup Tool
# Features: chunking, conversation memory, filtering, export, hybrid search,
# re-ranking, source highlighting, metadata, basic persistence
# Requirements: pip install openai python-dotenv streamlit pypdf requests beautifulsoup4

import os
import json
import hashlib
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Dict, Tuple
from pypdf import PdfReader
import requests
from bs4 import BeautifulSoup
from datetime import datetime

load_dotenv()

st.set_page_config(page_title="RAG Reference Tool", page_icon="📚", layout="wide")

# -----------------------------
# Persistence folder
# -----------------------------
DATA_DIR = "rag_data"
os.makedirs(DATA_DIR, exist_ok=True)

def save_documents(docs: List[Dict]):
    with open(os.path.join(DATA_DIR, "documents.json"), "w") as f:
        json.dump(docs, f)

def load_saved_documents() -> List[Dict]:
    path = os.path.join(DATA_DIR, "documents.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return []

# -----------------------------
# OpenAI client
# -----------------------------
@st.cache_resource
def get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("OPENAI_API_KEY not found.")
        st.stop()
    return OpenAI(api_key=api_key)

client = get_client()

# -----------------------------
# Chunking
# -----------------------------
def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> List[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def process_document(doc_id: str, text: str) -> List[Dict]:
    chunks = chunk_text(text)
    processed = []
    for i, chunk in enumerate(chunks):
        if chunk.strip():
            processed.append({
                "id": f"{doc_id} [chunk {i+1}]",
                "doc_id": doc_id,
                "chunk_index": i + 1,
                "text": chunk.strip(),
                "uploaded_at": datetime.now().isoformat()
            })
    return processed

# -----------------------------
# Loaders
# -----------------------------
def extract_text_from_pdf(file) -> str:
    reader = PdfReader(file)
    return "\n".join(page.extract_text() or "" for page in reader.pages)

def load_uploaded_files(uploaded_files) -> List[Dict]:
    all_chunks = []
    for uploaded_file in uploaded_files:
        name = uploaded_file.name
        if name.lower().endswith(".pdf"):
            text = extract_text_from_pdf(uploaded_file)
        elif name.lower().endswith((".txt", ".md", ".markdown")):
            text = uploaded_file.read().decode("utf-8")
        else:
            continue
        if text.strip():
            all_chunks.extend(process_document(name, text))
    return all_chunks

def load_owasp_genai_resources() -> List[Dict]:
    url = "https://genai.owasp.org/resources/"
    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        chunks = []
        for h in soup.find_all(["h3", "h4"]):
            title = h.get_text(strip=True)
            if len(title) < 10:
                continue
            desc = ""
            nxt = h.find_next_sibling()
            if nxt:
                desc = nxt.get_text(strip=True)[:2000]
            text = f"{title}\n\n{desc}" if desc else title
            chunks.extend(process_document(f"OWASP - {title[:60]}", text))
        return chunks[:40]
    except Exception as e:
        st.error(f"OWASP load failed: {e}")
        return []

# -----------------------------
# Embeddings & retrieval
# -----------------------------
@st.cache_data
def get_embedding(text: str):
    text = text[:8000]
    return client.embeddings.create(model="text-embedding-3-small", input=text).data[0].embedding

def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(y * y for y in b) ** 0.5
    return dot / (na * nb)

def hybrid_retrieve(query: str, chunks: List[Dict], top_k: int = 5) -> List[Dict]:
    q_emb = get_embedding(query)
    scored = []
    query_lower = query.lower()
    for c in chunks:
        vec_score = cosine_similarity(q_emb, get_embedding(c["text"]))
        kw_score = 1.0 if any(word in c["text"].lower() for word in query_lower.split() if len(word) > 3) else 0.0
        final = vec_score + (0.3 * kw_score)
        scored.append((final, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored[:top_k]]

def rerank(query: str, candidates: List[Dict]) -> List[Dict]:
    if len(candidates) <= 2:
        return candidates
    prompt = f"Query: {query}\n\nRank the following passages by relevance (most relevant first). Return only the numbers in order.\n\n"
    for i, c in enumerate(candidates):
        prompt += f"{i+1}. {c['text'][:400]}\n\n"
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        order = [int(x) for x in resp.choices[0].message.content.replace(",", " ").split() if x.isdigit()]
        ranked = [candidates[i-1] for i in order if 1 <= i <= len(candidates)]
        return ranked or candidates
    except:
        return candidates

def generate_answer(question: str, chunks: List[Dict], history: List[Dict]) -> Tuple[str, List[Dict]]:
    retrieved = hybrid_retrieve(question, chunks)
    retrieved = rerank(question, retrieved)
    
    context = "\n\n".join([
        f"[Source: {c['id']}]\n{c['text']}"
        for c in retrieved
    ])
    
    messages = [{"role": "system", "content": "You are a helpful reference assistant. Answer using only the provided context. Cite sources. If you don't know, say so."}]
    for msg in history[-6:]:
        messages.append(msg)
    messages.append({"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"})
    
    resp = client.chat.completions.create(model="gpt-4o-mini", messages=messages, temperature=0.2)
    return resp.choices[0].message.content, retrieved

def generate_summary(chunks: List[Dict]) -> str:
    text = "\n\n".join([c["text"][:1500] for c in chunks[:15]])
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"Create a clear structured summary of these documents:\n\n{text}"}],
        temperature=0.3
    )
    return resp.choices[0].message.content

# -----------------------------
# Session state
# -----------------------------
if "chunks" not in st.session_state:
    st.session_state.chunks = load_saved_documents()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "selected_docs" not in st.session_state:
    st.session_state.selected_docs = []

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.header("Documents")

uploaded = st.sidebar.file_uploader("Upload files", type=["pdf", "txt", "md"], accept_multiple_files=True)
if uploaded:
    with st.spinner("Processing..."):
        new_chunks = load_uploaded_files(uploaded)
        st.session_state.chunks.extend(new_chunks)
        save_documents(st.session_state.chunks)
        st.sidebar.success(f"Added {len(new_chunks)} chunks")

if st.sidebar.button("Load OWASP GenAI"):
    with st.spinner("Loading..."):
        owasp = load_owasp_genai_resources()
        st.session_state.chunks.extend(owasp)
        save_documents(st.session_state.chunks)
        st.sidebar.success(f"Added {len(owasp)} chunks")

if st.sidebar.button("Clear all documents"):
    st.session_state.chunks = []
    save_documents([])
    st.rerun()

if st.session_state.chunks:
    doc_ids = sorted(set(c["doc_id"] for c in st.session_state.chunks))
    st.session_state.selected_docs = st.sidebar.multiselect(
        "Filter documents", doc_ids, default=doc_ids
    )

    st.sidebar.subheader("Loaded")
    for did in doc_ids:
        count = sum(1 for c in st.session_state.chunks if c["doc_id"] == did)
        st.sidebar.caption(f"• {did[:50]}… ({count} chunks)")

    if st.sidebar.button("Generate Summary"):
        filtered = [c for c in st.session_state.chunks if c["doc_id"] in st.session_state.selected_docs]
        with st.spinner("Summarizing..."):
            summary = generate_summary(filtered)
            st.session_state.messages.append({"role": "assistant", "content": f"**Summary**\n\n{summary}"})

# -----------------------------
# Main chat
# -----------------------------
st.title("📚 RAG Reference Tool")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if not st.session_state.chunks:
    st.info("Upload documents or load OWASP resources to begin.")
else:
    if prompt := st.chat_input("Ask a question..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        filtered = [c for c in st.session_state.chunks if c["doc_id"] in st.session_state.selected_docs]
        
        with st.chat_message("assistant"):
            with st.spinner("Searching..."):
                if any(w in prompt.lower() for w in ["summarize", "summary", "overview"]):
                    answer = generate_summary(filtered)
                    sources = []
                else:
                    answer, sources = generate_answer(prompt, filtered, st.session_state.messages)
                
                st.markdown(answer)
                
                if sources:
                    with st.expander("Sources"):
                        for s in sources:
                            st.markdown(f"**{s['id']}**")
                            st.caption(s["text"][:500] + "...")
                
                if st.button("Export this answer"):
                    export = f"# Answer\n\n{answer}\n\n## Sources\n"
                    for s in sources:
                        export += f"- {s['id']}\n"
                    st.download_button("Download Markdown", export, file_name="rag_answer.md")

        st.session_state.messages.append({"role": "assistant", "content": answer})
