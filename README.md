# Simple RAG Application Starter

A minimal Retrieval-Augmented Generation (RAG) app using the OpenAI API.

## Streamlit UI (recommended)

```bash
pip install openai python-dotenv streamlit pypdf requests beautifulsoup4
streamlit run streamlit_rag.py
```

Then:
1. Open the URL (usually http://localhost:8501)
2. **Upload** PDF/TXT/Markdown files, **or**
3. Click **“Load OWASP GenAI Resources”** in the sidebar to pull titles and descriptions from https://genai.owasp.org/resources
4. Ask questions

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
- One-click load of OWASP GenAI Security resources
- Retrieves the most relevant pieces for your question
- Generates a grounded answer with source references

## Notes

- The OWASP loader currently pulls titles + short descriptions from the resources page (full PDF content requires manual upload of the downloaded files).
- Never commit your `.env` file.
