# Simple RAG Application Starter (OpenAI API)
# Requirements: pip install openai python-dotenv

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# -----------------------------
# 1. Sample documents (replace with your own)
# -----------------------------
documents = [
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
# 2. Simple embedding + retrieval
# -----------------------------
def get_embedding(text):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

# Pre-compute embeddings for our small document set
print("Embedding documents...")
doc_embeddings = []
for doc in documents:
    embedding = get_embedding(doc["text"])
    doc_embeddings.append({
        "id": doc["id"],
        "text": doc["text"],
        "embedding": embedding
    })
print("Done.\n")

def cosine_similarity(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    norm_a = sum(x*x for x in a) ** 0.5
    norm_b = sum(y*y for y in b) ** 0.5
    return dot / (norm_a * norm_b)

def retrieve(query, top_k=2):
    query_embedding = get_embedding(query)
    scored = []
    for doc in doc_embeddings:
        score = cosine_similarity(query_embedding, doc["embedding"])
        scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored[:top_k]]

# -----------------------------
# 3. Generate answer with retrieved context
# -----------------------------
def ask(question):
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
    
    print(f"\nQuestion: {question}")
    print(f"\nAnswer:\n{answer}")
    print("\n" + "="*60)

# -----------------------------
# 4. Interactive loop
# -----------------------------
if __name__ == "__main__":
    print("Simple RAG Demo (OpenAI API)")
    print("Type your question (or 'quit' to exit)\n")
    
    while True:
        question = input("You: ").strip()
        if question.lower() in ("quit", "exit", "q"):
            break
        if question:
            ask(question)
