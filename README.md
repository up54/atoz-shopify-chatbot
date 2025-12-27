# AtoZ Shopify — AI Chatbot for Customer Support

An end‑to‑end, production‑ready starter project for a customer‑support chatbot for **AtoZ Shopify**, an electronics retailer. It includes:

- FastAPI backend with modular **intent engine**, **RAG** over FAQs/Policies/Catalog, and **LLM orchestration** (OpenAI by default).
- FAISS vector index built from local docs for grounded answers.
- SQLite for quick start (swap to Postgres later).
- Minimal web chat frontend (drop‑in widget).
- Ticket creation + escalation flow.
- Analytics events (console & file logging) for KPIs.
- Docker support.

## Quick Start (Local, no Docker)

1. **Python 3.10+** recommended.
2. Create a virtual env and install dependencies:
   ```bash
   cd backend
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Add your keys in `.env` (create from sample):
   ```bash
   cp .env.sample .env
   # then edit .env
   ```
4. **Bootstrap vector index** (from `data/`):
   ```bash
   cd ..
   python scripts/bootstrap_index.py
   ```
5. **Run API**:
   ```bash
   uvicorn backend.app:app --reload --port 8000
   ```
6. **Open frontend**:
   - Serve `frontend/` with any static server (e.g. `python -m http.server 5500` from the project root) and visit http://localhost:5500/frontend
   - Or open `frontend/index.html` directly (some browsers restrict fetch from file://).

## Docker

```bash
docker compose up --build
# API at http://localhost:8000
# Frontend at http://localhost:5173 (if you switch to Vite) — current static index can be served by any nginx container.
```

## Project Structure

```
backend/
  app.py
  db.py
  settings.py
  models/
    ticket.py
  routers/
    chat.py
    ticket.py
  services/
    nlp.py
    rag.py
    llm.py
    guardrails.py
    analytics.py
  utils/
    text.py
data/
  faqs.csv
  catalog.csv
  policies.md
frontend/
  index.html
  styles.css
  script.js
scripts/
  bootstrap_index.py
requirements.txt
Dockerfile
docker-compose.yml
.env.sample
```

## Core Concepts

- **Intent first, then RAG, then LLM**: classify user goal → fetch relevant knowledge → draft answer via LLM → apply guardrails → finalize.
- **Escalation**: low confidence or harmful intent routes to human & creates a ticket.
- **Grounding**: answers cite `faqs/catalog/policies` snippets.
- **Observability**: logs each turn with intent/latency/confidence.

## Extending

- Swap LLM provider in `services/llm.py` (OpenAI / Azure / local).
- Add intents & training utterances in `services/nlp.py`.
- Add new docs in `data/` and re‑run `scripts/bootstrap_index.py`.
- Replace SQLite with Postgres (SQLAlchemy URLs).

---

© 2025 AtoZ Shopify. MIT License.
