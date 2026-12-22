# Simple RAG with Streamlit UI
# Requirements: pip install openai python-dotenv streamlit

import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from typing import Tuple, List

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
st.caption("Retrieval-Augmented Generation using OpenAI")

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
# Sample documents
# -----------------------------
DOCUMENTS = [
    {
        "id": "doc1",
        "text": """
        Runtime Application Self-Protection (RASP) is a security technology that instruments 
        applications to detect and prevent attacks in real time. Unlike traditional WAFs, 
        RASP runs inside the application and has full context of the request and application logic.
        """
    },
    {
        "id": "doc2",
        "text": """
        Prompt injection is an attack where an adversary crafts input that causes a large language 
        model to ignore its original instructions and follow the attacker's instead. Indirect prompt 
        injection occurs when the malicious instructions are hidden in data the model retrieves 
        (e.g., documents, web pages, or tool outputs).
        """
    },
    {
        "id": "doc3",
        "text": """
        Retrieval-Augmented Generation (RAG) combines a retrieval system with a generative model. 
        Relevant document chunks are retrieved based on the user's query and then provided as 
        context to the LLM so it can generate more accurate, grounded answers.
        """
    },
    {
        "id": "doc4",
        "text": """
        Kubernetes is an open-source container orchestration platform. In security contexts, 
        runtime protection tools are often deployed as DaemonSets or sidecar containers to 
        monitor and protect workloads running in EKS, AKS, or GKE clusters.
        """
    }
]

# -----------------------------
# Embedding & retrieval
# -----------------------------
@st.cache_data
def get_embedding(text: str):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

@st.cache_resource
def build_doc_embeddings():
    embeddings = []
    for doc in DOCUMENTS:
        embedding = get_embedding(doc["text"])
        embeddings.append({
            "id": doc["id"],
            "text": doc["text"],
            "embedding": embedding
        })
    return embeddings

doc_embeddings = build_doc_embeddings()

def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(y * y for y in b) ** 0.5
    return dot / (norm_a * norm_b)

def retrieve(query: str, top_k: int = 2):
    query_embedding = get_embedding(query)
    scored = []
    for doc in doc_embeddings:
        score = cosine_similarity(query_embedding, doc["embedding"])
        scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored[:top_k]]

def generate_answer(question: str) -> Tuple[str, List]:
    retrieved = retrieve(question)
    
    context = "\n\n".join([
        f"[Source: {doc['id']}]\n{doc['text'].strip()}"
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
# Chat UI
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask a question about the documents..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer, sources = generate_answer(prompt)
            st.markdown(answer)
            
            # Show sources in an expander
            with st.expander("📄 Sources used"):
                for src in sources:
                    st.markdown(f"**{src['id']}**")
                    st.caption(src["text"].strip()[:300] + "...")
    
    # Save assistant message
    st.session_state.messages.append({"role": "assistant", "content": answer})
