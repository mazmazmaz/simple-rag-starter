# RAG Reference Tool

An improved Retrieval-Augmented Generation app designed as a personal reference lookup tool.

## Features

- **Chunking** — Long documents are split into overlapping chunks for better retrieval
- **Hybrid search** — Combines vector similarity + keyword matching
- **Re-ranking** — LLM re-ranks retrieved chunks for relevance
- **Conversation memory** — Remembers recent questions in the session
- **Document filtering** — Choose which documents to search
- **Source highlighting** — Shows the exact chunk used
- **Summaries** — Generate overview of loaded documents
- **Export answers** — Download answer + sources as Markdown
- **Persistence** — Documents are saved locally and reloaded on restart
- **Metadata** — Chunk index and document name shown in sources
- **OWASP GenAI loader** — One-click load of resource titles/descriptions

## Run

```bash
pip install openai python-dotenv streamlit pypdf requests beautifulsoup4
streamlit run streamlit_rag.py
```

Create a `.env` file with your OpenAI key:

```
OPENAI_API_KEY=sk-your-key-here
```

Documents are saved in the `rag_data/` folder so they persist between sessions.
