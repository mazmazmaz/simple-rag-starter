# Simple RAG Application Starter

A minimal Retrieval-Augmented Generation (RAG) app using the OpenAI API.

## Two ways to run it

### 1. Terminal version
```bash
python simple_rag.py
```

### 2. Streamlit UI (recommended)
```bash
streamlit run streamlit_rag.py
```
Then open the URL shown in your terminal (usually http://localhost:8501).

## Setup

1. Install dependencies:
   ```bash
   pip install openai python-dotenv streamlit
   ```

2. Create a `.env` file:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```
   (Copy from `.env.example` and fill in your key)

## What it does

- Embeds a small set of sample documents (RASP, prompt injection, RAG, Kubernetes)
- Retrieves the most relevant chunks for your question using cosine similarity
- Sends the retrieved context + question to GPT-4o-mini
- Returns an answer with source references

## Next steps (when you're ready)

- Replace the sample documents with real files (PDFs, Markdown, etc.)
- Add proper chunking for longer documents
- Use a vector database (Chroma, FAISS, Pinecone, etc.)
- Experiment with different embedding models or retrieval strategies

## Security notes

- This starter trusts the documents completely. In production, think about document sanitization and indirect prompt injection.
- API keys should never be committed to git.
