# ShopSphere — Project Context

> **Last Verified Against Codebase:** 2026-12-15 (static inspection; runtime imports blocked by missing dependencies)
> **Source of Truth:** Python files in the repository root (`Full_Project/`). Unverified runtime behaviors are explicitly marked.

---

## 1. Project Overview

**ShopSphere — Enterprise AI Customer Support Copilot** is a Python-based AI support assistant built for customer support employees at a fictional e-commerce company (**ShopSphere**). Instead of manually searching a multi-page policy PDF and querying customer/order databases separately, a support agent asks questions in natural language (English, Hindi, or Hinglish) and receives answers synthesized by a tool-calling Gemini agent backed by:

- **ChromaDB (RAG)** for unstructured company policies, FAQs, warranty, shipping, return/refund rules, payments, and product information.
- **SQLite** for exact structured lookups of customers, orders, and historical support tickets.
- **PostgreSQL** for LangGraph conversation checkpoints and rolling summaries.

All company policies, customers, orders, and tickets in this repository are synthetic/fictional data created for learning and prototyping.

---

## 2. Project Objectives & Problem Statement

### Problem Statement
Customer support agents often need to combine **unstructured policy rules** (e.g., category-specific return windows, Plus membership perks, COD limits) with **exact transactional records** (e.g., delivery date, item category, customer tier, past complaints). Pure RAG cannot safely look up exact order IDs, while pure SQL cannot answer free-form policy questions.

### Objectives
- Route policy questions to semantic vector search (`ChromaDB`) with page-level citations.
- Route customer/order/ticket lookups to read-only, parameterized SQL queries (`SQLite`).
- Combine policy and database facts in a single multi-step agent response.
- Refuse to fabricate missing records ("not found" handling).
- Reply in the user's language (English, Hindi, or Hinglish).
- Provide both a CLI loop and an interactive Streamlit web UI showing tool-call transparency.

### Target Users
- **Primary users:** ShopSphere customer support employees (internal copilot, not a customer-facing public portal).
- **Developers / AI Agents:** Engineers extending the prototype toward production reliability and evaluation.

---

## 3. Tech Stack

| Layer | Technology / Package | Notes |
|---|---|---|
| Language | Python | Standard library modules: `sqlite3`, `json`, `re`, `os`, `random`, `datetime`, `pathlib` |
| Agent Framework | `langchain`, `langchain-core`, `langgraph`, `langgraph-checkpoint-postgres`, `langsmith` | `agent.py` uses a PostgreSQL checkpointer and LLM conversation summaries |
| LLM Provider | `langchain-google-genai` | `ChatGoogleGenerativeAI` (Google Gemini) |
| Vector Store | `langchain-chroma`, `chromadb` | Local persistent ChromaDB (`Chroma_db/`) |
| Embeddings | `langchain-huggingface`, `sentence-transformers` | `sentence-transformers/all-MiniLM-L6-v2` (normalized embeddings) |
| Document Loading & Splitting | `langchain-community`, `pypdf`, `langchain-text-splitters` | `PyPDFLoader`, `RecursiveCharacterTextSplitter` |
| Relational Database | `sqlite3` (Python stdlib) | Local database `shopsphere.db` |
| Conversation State | PostgreSQL (`langgraph-checkpoint-postgres`, `psycopg`) | Threaded LangGraph checkpoints configured with `POSTGRES_URI` |
| Web UI | `streamlit` | Chat interface + expandable tool trace |
| Configuration | `python-dotenv` | Loads `.env` variables |

---

## 4. Current Implementation Status

| Capability | Status | Evidence / Reality Check |
|---|---|---|
| Policy RAG ingestion | **Implemented (with bugs)** | `vector_db.py` loads PDF, splits, embeds, persists to `Chroma_db/`. Contains path bug and no-op regex footer removal (see Section 12). |
| Policy RAG retrieval tool (`search_policy`) | **Implemented** | `retriever.py` + `tools.py` retrieve top 4 chunks from `Chroma_db/` with page metadata. |
| SQLite synthetic database generation | **Implemented** | `SQL.py` generates `shopsphere.db` with 40 customers, 120 orders, 30 tickets. |
| Order lookup tool (`lookup_order`) | **Implemented** | `sql_tools.py` + `tools.py` perform read-only parameterized lookup by `order_id`. |
| Customer history tool (`lookup_customer_history`) | **Implemented** | `sql_tools.py` + `tools.py` return customer profile, orders, and tickets by `customer_id`. |
| Deterministic return-window calculator (`check_return_window`) | **NOT Implemented (Docs/UI mismatch)** | Listed in `UI_app.py` (`TOOL_LABELS` & sidebar) and `README.md`, **but does not exist in `tools.py`, `sql_tools.py`, or `agent.py`**. Return eligibility math is currently performed by the LLM. |
| Gemini tool-calling graph | **Implemented** | `agent.py` compiles a LangGraph `StateGraph` with assistant/tool nodes and conditional tool routing. |
| Short-term conversation memory | **Implemented** | PostgreSQL stores per-thread graph state; when history exceeds 60 messages the LLM summarizes older conversation and trims it from active context. |
| Terminal CLI chat | **Implemented** | `main.py` interactive loop retaining last 20 user/assistant text turns. |
| Streamlit Web UI | **Implemented** | `UI_app.py` chat interface with sample prompt buttons, session state, and tool-trace expander. |
| `requirements.txt` | **Created (uncommitted edits)** | Lists core dependencies; exact version pins are not frozen because `.venv` is currently empty. |
| Automated tests & evaluation suite | **Not Implemented** | Only ad-hoc `if __name__ == "__main__":` test blocks exist in individual files. |
| Authentication / RBAC / Rate limiting | **Not Implemented** | No user auth or guardrails exist. |

---

## 5. Main Application Components & Python Modules

| File | Responsibility | Key Exports / Entry Points | Dependencies |
|---|---|---|---|
| [config.py](config.py) | Central paths/settings plus `POSTGRES_URI`; calls `load_dotenv()`. | Constants + `__main__` path check | `os`, `pathlib`, `python-dotenv` |
| [llm.py](llm.py) | Creates Gemini chat model instance via `ChatGoogleGenerativeAI`. | `get_llm()` + `__main__` test call | `langchain_google_genai`, `config`, `python-dotenv` |
| [retriever.py](retriever.py) | Initializes `HuggingFaceEmbeddings`, opens existing `Chroma_db/`, exposes retriever. | `get_vector_db()`, `get_retriever()` + `__main__` test queries | `langchain_huggingface`, `langchain_chroma`, `config` |
| [sql_tools.py](sql_tools.py) | Read-only SQLite access (`mode=ro`) with parameterized queries for orders and customer history. | `_get_conn()`, `get_order(order_id)`, `get_customer_history(customer_id)` + `__main__` test | `sqlite3`, `config` |
| [tools.py](tools.py) | Instantiates retriever at module level; wraps RAG and SQL functions as LangChain `@tool` objects. | `search_policy`, `lookup_order`, `lookup_customer_history`, `tools` list + `__main__` test | `json`, `langchain_core`, `sql_tools`, `retriever` |
| [agent.py](agent.py) | Builds the PostgreSQL-backed LangGraph, summarizes history beyond 60 messages, and extracts Gemini response text. | `SYSTEM_PROMPT`, `build_agent()`, `delete_conversation()`, `extract_text()`, `ask()` | `langgraph`, `langgraph-checkpoint-postgres`, `langchain-core`, `llm`, `tools` |
| [main.py](main.py) | Terminal REPL with a process-unique LangGraph thread and bounded short-term message state. | main() entry point | agent, uuid |
| [UI_app.py](UI_app.py) | Streamlit web application with per-session LangGraph thread, chat history, and tool trace viewer. | Streamlit script | streamlit, agent, uuid |
| [SQL.py](SQL.py) | One-time synthetic database builder that deletes and recreates `shopsphere.db`. | Top-level script (no `__main__` guard) | `os`, `random`, `sqlite3`, `datetime` |
| [vector_db.py](vector_db.py) | One-time RAG ingestion script that loads `ShopSphere_Knowledge_Base.pdf`, splits into chunks, embeds, and saves to `Chroma_db/`. | Top-level script (no `__main__` guard) | `langchain_community`, `pypdf`, `langchain_text_splitters`, `langchain_huggingface`, `langchain_chroma`, `re` |
| [docker-compose.yml](../docker-compose.yml) | Local PostgreSQL 16 service exposed on host port `5442`, with a named volume for durable database files. | `docker compose up -d postgres` | Docker Desktop |

---

## 6. Agent & Tool Functionality

### Agent Initialization (`agent.py`)
- `build_agent()` compiles a LangGraph `StateGraph(MessagesState)` with an assistant node, a `ToolNode`, conditional routing via `tools_condition`, and a loop from tools back to the assistant.
- The assistant node binds the registered tools to `get_llm()`, adds the system prompt (including the current date), and appends its response to the graph's message state.
- `build_agent()` compiles with `PostgresSaver`; callers pass one new user message plus `configurable.thread_id`, and PostgreSQL restores that thread's structured messages and summary.
- When active messages exceed 60, the summary node asks Gemini to update a concise summary of older messages and removes those messages from the active context.
- `delete_conversation(thread_id)` deletes that thread's PostgreSQL checkpoints and writes. The UI calls it from Clear Chat.
- `extract_text(message)` handles `message.content` when it is either a `str` or a `list` of dicts/strings (since Gemini responses sometimes return structured content parts).

### Available Tools (`tools.py`)
1. **`search_policy(query: str) -> str`**
   - Calls `retriever.invoke(query)` (retrieves `k=4` chunks from `Chroma_db/`).
   - Returns `"No relevant policy information found."` if empty, otherwise joins chunks with `[Source: page{d.metadata.get('page')}]`.
2. **`lookup_order(order_id: str) -> str`**
   - Normalizes input via `order_id.strip().upper()`.
   - Calls `sql_tools.get_order(...)`.
   - Returns `"No order Found with ID {order_id}."` or JSON string of the order row.
3. **`lookup_customer_history(customer_id: str) -> str`**
   - Normalizes input via `customer_id.strip().upper()`.
   - Calls `sql_tools.get_customer_history(...)`.
   - Returns `"No customer found with ID {customer_id}."` or JSON string containing `customer`, `orders` (sorted newest `order_date` first), and `tickets` (sorted newest `created_on` first).

> **Important:** `UI_app.py` defines `TOOL_LABELS["check_return_window"]`, and `README.md` previously documented `check_return_window` as an active tool, but **no such tool exists in the Python codebase**.

---

## 7. RAG Implementation

### Offline Ingestion (`vector_db.py`)
- **Loader:** `PyPDFLoader("Full_Project/ShopSphere_Knowledge_Base.pdf")`
- **Page trimming:** `docs = docs[:-7]` (drops the last 7 pages of the PDF).
- **Footer cleaning (broken):** Runs `re.sub(...)` into local variable `text` without writing back to `d.page_content`.
- **Splitter:** `RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=70)`
- **Embeddings:** `HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2", encode_kwargs={"normalize_embeddings": True})`
- **Vector store:** `Chroma.from_documents(documents=chunks, embedding=embed_model, persist_directory="Chroma_db")`
- **Current artifact:** `Chroma_db/` exists on disk (~5 MB `chroma.sqlite3` + HNSW segment files). Exact chunk count inside `Chroma_db/` was not queried directly.

### Online Retrieval (`retriever.py`)
- Loads the **same** `sentence-transformers/all-MiniLM-L6-v2` model with `normalize_embeddings=True`.
- Opens existing `Chroma` store at `str(CHROMA_DIR)` (no document ingestion).
- Exposes `.as_retriever(search_kwargs={"k": 4})`.

---

## 8. Database Functionality (`SQL.py` & `sql_tools.py`)

### Schema (`shopsphere.db`)
Generated deterministically with `random.seed(7)` and `TODAY = date(2026, 9, 30)`:
- **`customers` (40 rows, `CUST-1001` .. `CUST-1040`):** `customer_id` (PK), `name`, `phone`, `email`, `city`, `is_plus` (`0` or `1`), `supercoins`, `joined_on`.
- **`orders` (120 rows, `SS-ORD-50001` .. `SS-ORD-50120`):** `order_id` (PK), `customer_id` (FK -> `customers`), `item`, `category` (7 categories), `amount`, `payment_method`, `city`, `status`, `order_date`, `delivery_date` (NULL if not `Delivered`/`Return Requested`/`Refund Completed`).
- **`tickets` (30 rows, `TKT-9001` .. `TKT-9030`):** `ticket_id` (PK), `customer_id` (FK -> `customers`), `order_id` (FK -> `orders`), `issue_type`, `status` (`Open`/`In Progress`/`Resolved`), `created_on`, `resolution`.
- **Indexes:** `idx_orders_customer`, `idx_tickets_customer`, `idx_tickets_order`.

### Runtime Access (`sql_tools.py`)
- Opens `shopsphere.db` via SQLite URI `file:<SQL_DB.as_posix()}?mode=ro` (`uri=True`) so agent tool calls cannot mutate data.
- Sets `conn.row_factory = sqlite3.Row` and converts rows to Python `dict`.
- All queries use `?` parameter binding.

---

## 9. Business Logic

Encoded primarily in `SYSTEM_PROMPT` inside `agent.py`:
1. **Policy-first rule:** Always call `search_policy` for policy questions; never answer policies from LLM memory.
2. **Combined order/return checks:** For questions about specific orders/customers (e.g., return eligibility, refund status), call both database lookup tools and `search_policy`, then check item category and `delivery_date` against `Today's date` (`date.today().isoformat()`).
3. **Plus loyalty highlighting:** Mention Plus benefits when `is_plus == 1`.
4. **No hallucination rule:** If a tool returns nothing, explicitly state that the information was not found.
5. **Citation rule:** Mention the source page when using policy information.
6. **Multilingual rule:** Reply in the user's language (Hindi, English, or Hinglish), concisely and clearly.

---

## 10. Configuration & Environment Variables

### Environment Variables (`.env`)
Loaded via `python-dotenv` (`load_dotenv()` in `config.py`):
- **`GOOGLE_API_KEY`** — API key used implicitly by `ChatGoogleGenerativeAI` (`langchain-google-genai`). Exact `.env` contents were not inspected.
- **`POSTGRES_URI`** — PostgreSQL connection URI used by LangGraph's `PostgresSaver`. Required for agent graph construction; checkpoint tables are initialized by `PostgresSaver.setup()`. Local Compose uses host port `5442`.

### Python Config Constants (`config.py`)
- `BASE`: `Path(__file__).parent`
- `CHROMA_DIR`: `BASE / "Chroma_db"`
- `SQL_DB`: `BASE / "shopsphere.db"`
- `PDF_PATH`: `BASE / "ShopSphere_Knowledge_Base.pdf"`
- `EMBED_MODEL_NAME`: `"sentence-transformers/all-MiniLM-L6-v2"`
- `TOP_K`: `0` *(defined in `config.py`, **not used** by `retriever.py`)*
- `LLM_MODEL_NAME`: `"gemini-3.5-flash"` *(imported in `llm.py`, **not used**)*
- `LLM_TEMPERATURE`: `4` *(imported in `llm.py`, **not used**)*

---

## 11. Current Limitations

- **No deterministic return-window calculator:** Date math is done by the LLM, which can miscalculate days or edge cases.
- **Short-term conversation memory:** PostgreSQL stores state by thread ID. Model context is bounded to a rolling summary plus at most 60 recent messages; summary quality depends on the Gemini model.
- **English-only embeddings:** `all-MiniLM-L6-v2` is English-focused; Hindi/Hinglish policy queries depend on the LLM rewriting queries into English before calling `search_policy`.
- **Dense-only vector search:** No hybrid/BM25 keyword matching, so exact coupon codes or SKU strings may retrieve poorly.
- **Static demo data:** `shopsphere.db` uses fixed synthetic data (`TODAY = 2026-09-30`), whereas `agent.py` evaluates against real `date.today()`. As calendar time progresses, synthetic orders drift further into the past and become ineligible for short return windows.
- **No automated tests, evaluation metrics, logging, or authentication.**

---

## 12. Known Issues & Bugs Found in Code

1. **`config.py` ignored/broken settings:**
   - `llm.py` imports `LLM_MODEL_NAME` and `LLM_TEMPERATURE` from `config.py` but ignores them, hardcoding `model="gemini-3.5-flash"`, `temperature=0`, and `max_retries=2`.
   - `config.py` sets `LLM_TEMPERATURE = 4` (invalid for Gemini API if actually wired in) and `TOP_K = 0`.
   - `retriever.py` imports `TOP_K`, `SQL_DB`, `PDF_PATH` from `config.py` (unused) and hardcodes `search_kwargs={"k": 4}`.
2. **Model name validity unverified:** `"gemini-3.5-flash"` is hardcoded in `llm.py` and `config.py`; live Gemini API compatibility has not been verified in this workspace.
3. **Ghost feature `check_return_window`:** Referenced in `UI_app.py` (`TOOL_LABELS` and sidebar) and older `README.md`, but absent from `tools.py` and `sql_tools.py`.
4. **`vector_db.py` path, regex, and guard bugs:**
   - Hardcodes `"Full_Project/ShopSphere_Knowledge_Base.pdf"` (fails when run from repo root `Full_Project/`) and `"Chroma_db"` instead of using `config.PDF_PATH` / `config.CHROMA_DIR`.
   - Regex footer stripping assigns to `text` without updating `d.page_content`, leaving footers intact in chunks.
   - No `if __name__ == "__main__":` guard; importing it executes ingestion immediately and duplicates chunks if `Chroma_db/` already exists.
5. **`SQL.py` path and guard bugs:**
   - Hardcodes `"shopsphere.db"` instead of `config.SQL_DB` and runs DB deletion/creation on import (no `if __name__ == "__main__":` guard).
6. **0-indexed PDF page citations:** `PyPDFLoader` stores 0-based `page` metadata, so `[Source: page0]` in `tools.py` is off by 1 compared to human PDF page numbers.
7. **PostgreSQL must be configured and running:** Set `POSTGRES_URI` in the environment or `.env`; start the included service with `docker compose up -d postgres`. `PostgresSaver.setup()` creates or migrates checkpoint tables when the graph is built. The service uses a named volume so container replacement preserves its data.
8. **SQLite connection leak on exception:** `sql_tools.py` calls `conn.close()` without a `try/finally` or context manager around query execution.
9. **Module-level embedding load:** `tools.py` executes `retriever = get_retriever()` at import time, slowing imports and requiring `Chroma_db/` + HuggingFace access just to import `tools`.
10. **Deprecated Streamlit argument:** `UI_app.py` uses `use_container_width=True` on `st.button`, which emits deprecation warnings in newer Streamlit releases.
11. **Runtime environment unverified:** The local `.venv/` has an empty `site-packages` directory and points to an external Anaconda Python executable outside workspace permissions; the application was not executed during this inspection.

---

## 13. Important Implementation Decisions

- **Dual-store separation (Vector DB + SQL):** Policy prose uses semantic similarity search in ChromaDB, while transactional customer/order records use exact SQLite lookups to prevent fuzzy-matching wrong orders.
- **Read-only SQLite + fixed tool surface:** SQLite is opened with `?mode=ro` and parameterized queries; there is no arbitrary text-to-SQL tool, reducing injection and mutation risks.
- **Single-responsibility module split:** Ingestion (`vector_db.py`, `SQL.py`) is separated from runtime (`retriever.py`, `sql_tools.py`, `tools.py`, `llm.py`, `agent.py`, `UI_app.py`, `main.py`).
- **Two UIs sharing one agent builder:** Both `UI_app.py` and `main.py` call `build_agent()` and `extract_text()` from `agent.py`.
