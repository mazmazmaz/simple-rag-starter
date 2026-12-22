# Simple RAG Application Starter

A minimal Retrieval-Augmented Generation (RAG) app using the OpenAI API.

## Streamlit UI with File Upload (recommended)

```bash
pip install openai python-dotenv streamlit pypdf
streamlit run streamlit_rag.py
```

Then:
1. Open the URL (usually http://localhost:8501)
2. Upload PDF, TXT, or Markdown files in the sidebar
3. Ask questions about your documents

## Terminal version (sample docs only)

```bash
python simple_rag.py
```

## Setup

Create a `.env` file:
```
OPENAI_API_KEY=sk-your-key-here
```

## What it does

- Upload real documents (PDF / TXT / Markdown)
- Embeds the content
- Retrieves the most relevant pieces for your question
- Generates a grounded answer with source references

## Next improvements

- Better chunking for long documents
- Vector database (Chroma / FAISS)
- Support for more file types
- Conversation memory

## Security notes

- This starter trusts the documents completely. In production, consider document sanitization and indirect prompt injection risks.
- Never commit your `.env` file.
