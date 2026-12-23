# RAG Reference Tool

A personal Retrieval-Augmented Generation (RAG) app built for reference lookup.  
Upload documents, RASP security logs, or load OWASP GenAI resources, then ask questions in natural language.

## Features

### Document Support
- **PDF, TXT, Markdown** — Standard document upload with automatic chunking
- **RASP JSON logs** — Specialized parsing for Imperva/Prevoty RASP event logs (newline-delimited JSON)
  - Extracts key fields based on event `category`
  - Path Traversal → path + access type
  - Injection events (HTML, JSON, XSS, etc.) → input + output
  - Command Injection → command
  - SQL Injection → query
  - Plus severity, mode, action, timestamp, and app name

### Retrieval & Answering
- **Chunking** — Documents are split into overlapping chunks for precise retrieval
- **Hybrid search** — Combines vector similarity with keyword matching
- **Re-ranking** — LLM re-ranks retrieved chunks by relevance before answering
- **Conversation memory** — Remembers recent turns so you can ask follow-up questions
- **Document filtering** — Multiselect in the sidebar to limit which documents are searched
- **Source highlighting** — Shows the exact chunk(s) used in the answer

### Other Capabilities
- **Summaries** — Generate a structured overview of currently loaded documents (sidebar button or by asking “summarize”)
- **Export answers** — Download the current answer + sources as Markdown
- **Persistence** — Loaded documents are saved locally in `rag_data/` and reloaded on restart
- **OWASP GenAI loader** — One-click import of titles and descriptions from the OWASP GenAI Security resources page
- **Metadata** — Chunk index, document name, and (for RASP logs) category shown in sources

## Quick Start

1. Install dependencies:
   ```bash
   pip install openai python-dotenv streamlit pypdf requests beautifulsoup4
   ```

2. Create a `.env` file in the project root:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

3. Run the app:
   ```bash
   streamlit run streamlit_rag.py
   ```

4. Open the URL shown in the terminal (usually http://localhost:8501).

## Usage Tips

- Upload one or more files in the sidebar, or click **Load OWASP GenAI**.
- Use the document filter to focus on specific files.
- Ask normal questions, or type “summarize” / “give me an overview” for a summary.
- For RASP logs, try queries like:
  - “Show me Path Traversal events”
  - “What paths were accessed?”
  - “Summarize high severity events”

## Project Structure

- `streamlit_rag.py` — Main Streamlit application
- `simple_rag.py` — Original terminal-only version (sample documents only)
- `rag_data/` — Local persistence folder (created automatically)
- `.env` — Your OpenAI API key (never commit this)

## Notes

- This is a personal reference tool. It treats uploaded content as trusted.
- API keys stay local and are never committed.
- The OWASP loader currently pulls titles and short descriptions; full PDF content requires manual upload.
