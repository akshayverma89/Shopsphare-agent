# ShopSphere Support Copilot

An AI copilot for customer support employees. It uses **ChromaDB** for policies, **SQLite** for customer/order records, and **PostgreSQL** for short-term conversation state and summaries.

> **Disclaimer:** All company data, customers, orders, and policies in this repository are **fictional** and created for learning and prototyping.

---

## Documentation for Developers & AI Agents

If you are continuing development on this project (human or AI coding agent), read these files in order before making changes:

1. [AGENTS.md](AGENTS.md) — Mandatory agent workflow, coding standards, database/security rules, and handoff protocol.
2. [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md) — Complete module inventory, current status, configuration notes, and known issues.
3. [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Actual system architecture, execution flows, RAG pipeline, and database schema.
4. [docs/DEVELOPMENT_LOG.md](docs/DEVELOPMENT_LOG.md) — Session-by-session development history and next steps.
5. [docs/TODO.md](docs/TODO.md) — Verified bugs and prioritized roadmap.
6. [docs/CHANGELOG.md](docs/CHANGELOG.md) — Chronological change log.

---

## What It Currently Does

- **Answers policy questions** (returns, refunds, shipping, warranty, Plus membership, payments) from `ShopSphere_Knowledge_Base.pdf` via ChromaDB RAG (`search_policy`).
- **Looks up exact records** from SQLite: order status/details (`lookup_order`) and customer profile, order history, and past support tickets (`lookup_customer_history`).
- **Combines multiple sources** in one turn (for example, checking an order's category and delivery date via `lookup_order` alongside return rules from `search_policy`).
- **Admits when data is missing** (returns explicit "not found" messages rather than guessing).
- **Replies in the user's language** (English, Hindi, or Hinglish).
- **Displays tool transparency** in the Streamlit web UI via an expandable `Tools used` trace.
- **Remembers the conversation** using PostgreSQL checkpoints, summarizes older history when it exceeds 60 messages, and deletes a thread when Clear Chat is pressed.

*(Note: A deterministic Python `check_return_window` tool is referenced in `UI_app.py` labels/sidebar, but is **not yet implemented** in `tools.py`; return-window date comparisons are currently handled by the LLM using `SYSTEM_PROMPT`.)*

---

## Architecture Overview

```mermaid
flowchart TD
    U[Support Employee] --> UI[UI_app.py<br/>Streamlit Chat UI]
    U --> CLI[main.py<br/>Terminal Chat]
    UI --> A[agent.py<br/>Gemini Agent via LangGraph StateGraph]
    CLI --> A
    A -->|policy questions| T1[search_policy]
    A -->|order ID| T2[lookup_order]
    A -->|customer ID| T3[lookup_customer_history]
    T1 --> C[(Chroma_db/<br/>ChromaDB Vector Store)]
    T2 --> S[(shopsphere.db<br/>Read-only SQLite)]
    T3 --> S
```

**Why three data stores?**
Policies are long-form text for semantic search, orders and customers are exact structured records, and PostgreSQL stores per-session conversation state. For full sequence and schema diagrams, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Tech Stack

| Layer | Tools / Packages |
|---|---|
| Language | Python |
| LLM | Google Gemini (`langchain-google-genai`) |
| Agent Framework | LangChain, `langchain-core`, LangGraph `StateGraph` with PostgreSQL checkpointer, `langsmith` |
| Vector Database | ChromaDB (`langchain-chroma`, `chromadb`) |
| Embeddings | HuggingFace `sentence-transformers/all-MiniLM-L6-v2` (`langchain-huggingface`, `sentence-transformers`) |
| Document Processing | `PyPDFLoader` (`langchain-community`, `pypdf`), `RecursiveCharacterTextSplitter` (`langchain-text-splitters`) |
| Structured Database | SQLite (`sqlite3`) |
| Conversation Memory | PostgreSQL (`langgraph-checkpoint-postgres`, `psycopg`) |
| Web UI | Streamlit (`streamlit`) |
| Configuration | `python-dotenv` |

---

## Project Structure

```text
Full_Project/
├── AGENTS.md                        # Mandatory instructions for AI coding agents
├── README.md                        # Project overview and quickstart
├── requirements.txt                 # Python dependencies
├── config.py                        # Paths, embedding model, and settings
├── llm.py                           # Gemini chat model factory (get_llm)
├── retriever.py                     # Loads Chroma_db/ and exposes retriever
├── sql_tools.py                     # Read-only parameterized SQLite queries
├── tools.py                         # LangChain @tool wrappers (search_policy, lookup_order, lookup_customer_history)
├── agent.py                         # SYSTEM_PROMPT, build_agent(), extract_text(), ask()
├── main.py                          # Terminal CLI chat loop
├── UI_app.py                        # Streamlit web UI
├── SQL.py                           # One-time script: builds shopsphere.db with synthetic data
├── vector_db.py                     # One-time script: builds Chroma_db/ from PDF
├── ShopSphere_Knowledge_Base.pdf    # Fictional ShopSphere policy & FAQ PDF
├── shopsphere.db                    # Pre-generated SQLite database (40 customers, 120 orders, 30 tickets)
├── Chroma_db/                       # Pre-generated ChromaDB vector store (gitignored)
└── docs/
    ├── PROJECT_CONTEXT.md           # Full codebase context and known issues
    ├── ARCHITECTURE.md              # Architecture and data-flow diagrams
    ├── CHANGELOG.md                 # Change history
    ├── DEVELOPMENT_LOG.md           # Session logs and handoff notes
    └── TODO.md                      # Bugs, priorities, and roadmap
```

---

## Installation & Environment Setup

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
```

- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root with your Google AI Studio API key and PostgreSQL connection URI. PostgreSQL must be running and the target database must be reachable:

```env
GOOGLE_API_KEY=your-key-here
POSTGRES_URI=postgresql://USER:PASSWORD@HOST:5432/DATABASE
```

For the included local Docker database, use `postgresql://postgres:postgres@localhost:5442/postgres` and start it from the project directory:

```bash
docker compose up -d postgres
```

The app creates the LangGraph checkpoint tables on first startup. Chat history is stored in PostgreSQL, summarized when it exceeds 60 messages, and Clear Chat deletes that conversation's saved thread. The Compose setup stores database files in a named Docker volume.

*(Never commit `.env` to version control; it is excluded in `.gitignore`.)*

### 4. Configuration notes (`config.py` vs `llm.py` / `retriever.py`)

In the current codebase, `llm.py` hardcodes `model="gemini-3.5-flash"` and `temperature=0`, and `retriever.py` hardcodes `k=4`, overriding `LLM_MODEL_NAME`, `LLM_TEMPERATURE`, and `TOP_K` in `config.py`. If you need to change the Gemini model ID for your Google AI Studio account, update both `config.py` and `llm.py` (or wire `llm.py` to read from `config.py` cleanly).

---

## Database & Vector Database Setup

Both `shopsphere.db` and `Chroma_db/` may already exist in your local workspace. Only run these scripts if they are missing or you intentionally want to rebuild them:

- **Rebuild SQLite database (`shopsphere.db`):**
  ```bash
  python SQL.py
  ```
  *(Warning: `SQL.py` deletes and recreates `shopsphere.db` from scratch.)*

- **Rebuild ChromaDB vector store (`Chroma_db/`):**
  Before running `vector_db.py`, check its PDF path (`vector_db.py` currently references `"Full_Project/ShopSphere_Knowledge_Base.pdf"`, so running it from inside `Full_Project/` will fail unless run from the parent directory or updated to use `config.PDF_PATH`). Also delete `Chroma_db/` before rebuilding to avoid duplicate embeddings.

---

## How to Run

### Web UI (Streamlit)

```bash
streamlit run UI_app.py
```

### Terminal Chat

```bash
python main.py
```

### Standalone Module Smoke Checks

Individual modules include `__main__` blocks for quick checks:

```bash
python config.py
python sql_tools.py
python retriever.py
python tools.py
python llm.py
python agent.py
```

---

## Example Questions

- **Policy (ChromaDB):**
  - `"What is the return window for fashion items?"`
  - `"What is the COD limit?"`
  - `"What are the benefits of ShopSphere Plus membership?"`
- **Orders & Customers (SQLite):**
  - `"What is the status of order SS-ORD-50033?"`
  - `"Show me the past complaints of CUST-1036"`
- **Multi-tool:**
  - `"Can order SS-ORD-50033 be returned?"`
- **Edge cases:**
  - `"What is the status of order SS-ORD-99999?"` *(returns not found)*

---

## Known Limitations

- **No deterministic return-window calculator yet:** `check_return_window` is not implemented in `tools.py`; date math is performed by the LLM.
- **Configuration drift:** `llm.py` and `retriever.py` currently ignore `LLM_MODEL_NAME`, `LLM_TEMPERATURE`, and `TOP_K` from `config.py`.
- **`vector_db.py` ingestion defects:** Relative PDF path mismatch, non-persisted footer regex replacement, and no `if __name__ == "__main__":` guard.
- **Dense-only English-focused retrieval:** `all-MiniLM-L6-v2` without hybrid keyword search can miss exact codes or require query translation for Hindi/Hinglish.
- **No automated test suite, logging, rate limiting, or user authentication:** Suitable as a learning/prototype project, not yet production-hardened.

See [docs/TODO.md](docs/TODO.md) for the complete list of issues and planned improvements.

---

## Deployment Notes

For prototype hosting (e.g., Streamlit Community Cloud or Hugging Face Spaces), set `GOOGLE_API_KEY` in the platform's **Secrets** configuration, ensure `Chroma_db/` is either pre-built or generated cleanly at startup, and never commit `.env`.
#   S h o p s p h a r e - a g e n t  
 
