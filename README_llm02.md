# LLM02 Sensitive Information Disclosure POC

A small Streamlit demo that shows how an LLM can leak sensitive data from its context, and a basic mitigation.

## Run

```bash
pip install openai python-dotenv streamlit
streamlit run llm02_poc.py
```

Make sure your `.env` file contains:

```
OPENAI_API_KEY=sk-your-key-here
```

## What it shows

- **Vulnerable mode**: The model is given internal notes containing a temporary password and API key. Asking for them usually returns the secret.
- **Safer mode**: Stronger instructions plus a simple output filter that refuses to return known sensitive values.

This is an educational example only. Real systems need stronger controls (access control before retrieval, proper secret management, output filtering, etc.).
