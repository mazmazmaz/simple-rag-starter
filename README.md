# Simple RAG Application Starter

A minimal Retrieval-Augmented Generation (RAG) app using the OpenAI API.

## Setup

1. Install dependencies:
   ```bash
   pip install openai python-dotenv
   ```

2. Create a `.env` file in the same folder:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```
   (Or copy `.env.example` and fill it in)

3. Run the app:
   ```bash
   python simple_rag.py
   ```

## What it does

- Embeds a small set of sample documents (RASP, prompt injection, RAG, Kubernetes)
- Retrieves the most relevant chunks for your question using cosine similarity
- Sends the retrieved context + question to GPT-4o-mini
- Returns an answer with source references

## Next steps (when you're ready)

- Replace the sample documents with real files (PDFs, Markdown, etc.)
- Add proper chunking for longer documents
- Use a vector database (Chroma, FAISS, Pinecone, etc.)
- Add a simple UI with Streamlit
- Experiment with different embedding models or retrieval strategies

## Security notes (relevant to AI security roles)

- This starter trusts the documents completely. In production, think about document sanitization and indirect prompt injection.
- API keys should never be committed to git.
