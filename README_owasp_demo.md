# OWASP LLM Top 10 (2026) — Combined Demo

A single Streamlit app that contains educational demos for all 10 OWASP LLM risks.

## Run

```bash
pip install openai python-dotenv streamlit
streamlit run owasp_llm_top10_demo.py
```

Make sure your `.env` file has:

```
OPENAI_API_KEY=sk-your-key-here
```

## Usage

1. Select a risk category from the dropdown.
2. Adjust the mode (vulnerable vs safer) where available.
3. Enter a prompt and click the button to see the result.

Each demo is intentionally simple and meant for learning. The individual `llm0X_poc.py` files still exist if you prefer to run them separately.
