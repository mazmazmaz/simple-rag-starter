# Simple RAG with Streamlit UI + File Upload
# Requirements: pip install openai python-dotenv streamlit pypdf

import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from typing import Tuple, List, Dict
from pypdf import PdfReader
import tempfile

load_dotenv()

# -----------------------------
# Page config
# -----------------------------
st.set_page_config(
    page_title="Simple RAG Demo",
    page_icon="📚",
    layout="centered"
)

st.title("📚 Simple RAG Demo")
st.caption("Retrieval-Augmented Generation using OpenAI — upload your own documents")

# -----------------------------
# Initialize OpenAI client
# -----------------------------
@st.cache_resource
def get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("OPENAI_API_KEY not found. Please set it in your .env file.")
        st.stop()
    return OpenAI(api_key=api_key)

client = get_client()

# -----------------------------
# Document loading helpers
# -----------------------------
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
            documents.append({
                "id": file_name,
                "text": content
            })
    
    return documents

# -----------------------------
# Embedding & retrieval
# -----------------------------
@st.cache_data
def get_embedding(text: str):
    # Truncate very long texts for embedding (OpenAI limit)
    text = text[:8000]
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

def build_doc_embeddings(documents: List[Dict]) -> List[Dict]:
    embeddings = []
    for doc in documents:
        embedding = get_embedding(doc["text"])
        embeddings.append({
            "id": doc["id"],
            "text": doc["text"],
            "embedding": embedding
        })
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
        f"[Source: {doc['id']}]\n{doc['text'][:2000].strip()}"  # Limit context length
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
    
    answer = response.choices[0].message.content
    return answer, retrieved

# -----------------------------
# Sidebar: File upload
# -----------------------------
st.sidebar.header("Upload Documents")
uploaded_files = st.sidebar.file_uploader(
    "Upload PDF, TXT, or Markdown files",
    type=["pdf", "txt", "md", "markdown"],
    accept_multiple_files=True
)

# Load documents
if "documents" not in st.session_state:
    st.session_state.documents = []
    st.session_state.doc_embeddings = []

if uploaded_files:
    with st.spinner("Processing documents..."):
        new_docs = load_uploaded_files(uploaded_files)
        if new_docs:
            st.session_state.documents = new_docs
            st.session_state.doc_embeddings = build_doc_embeddings(new_docs)
            st.sidebar.success(f"Loaded {len(new_docs)} document(s)")

# Show loaded docs
if st.session_state.documents:
    st.sidebar.subheader("Loaded documents")
    for doc in st.session_state.documents:
        st.sidebar.caption(f"• {doc['id']} ({len(doc['text'])} chars)")

# -----------------------------
# Chat UI
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if not st.session_state.doc_embeddings:
    st.info("👈 Upload one or more documents in the sidebar to get started.")
else:
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                answer, sources = generate_answer(prompt, st.session_state.doc_embeddings)
                st.markdown(answer)
                
                # Show sources
                with st.expander("📄 Sources used"):
                    for src in sources:
                        st.markdown(f"**{src['id']}**")
                        preview = src["text"].strip()[:400]
                        st.caption(preview + ("..." if len(src["text"]) > 400 else ""))
        
        # Save assistant message
        st.session_state.messages.append({"role": "assistant", "content": answer})
