# ShopSphere — System Architecture

> **Accuracy Guarantee:** Architecture descriptions and diagrams reflect the implementation as of `2026-12-15`. Planned or unimplemented components (such as `check_return_window`) are explicitly called out.

---

## 1. High-Level Architecture

ShopSphere uses an explicit **LangGraph tool-calling workflow** with a PostgreSQL checkpointer for conversation state, **ChromaDB** for policy RAG, and read-only **SQLite** for customer/order/ticket lookups.

```mermaid
flowchart TD
    User[Support Employee] -->|Web Browser| UI[UI_app.py<br/>Streamlit Chat UI]
    User -->|Terminal| CLI[main.py<br/>CLI REPL Loop]

    UI -->|cached build_agent| Agent[agent.py<br/>LangGraph StateGraph]
    CLI -->|build_agent| Agent

    Agent <-->|ChatGoogleGenerativeAI| LLM[llm.py<br/>Google Gemini API]

    Agent -->|tool call| T1[tools.py: search_policy]
    Agent -->|tool call| T2[tools.py: lookup_order]
    Agent -->|tool call| T3[tools.py: lookup_customer_history]

    T1 -->|k=4 similarity search| Ret[retriever.py<br/>HuggingFaceEmbeddings]
    Ret -->|read| Chroma[(Chroma_db/<br/>Policy Vector Store)]

    T2 -->|get_order| SQLTools[sql_tools.py<br/>Read-only URI + ? params]
    T3 -->|get_customer_history| SQLTools
    SQLTools -->|SELECT| SQLite[(shopsphere.db<br/>SQLite DB)]
    Agent -->|thread checkpoints| Memory[(PostgreSQL)]
```

*(Note: `UI_app.py` contains a display label in `TOOL_LABELS` for `check_return_window`, but no fourth tool is implemented or registered in `tools.py`.)*

---

## 2. Component Responsibilities

| Component | File | Role |
|---|---|---|
| **Configuration** | `config.py` | Loads `.env` via `load_dotenv()`. Defines data paths, model settings, and `POSTGRES_URI` for LangGraph checkpoint storage. |
| **LLM Provider** | `llm.py` | Instantiates `ChatGoogleGenerativeAI` with hardcoded `model="gemini-3.5-flash"`, `temperature=0`, `max_retries=2`. |
| **Vector Store / Retriever** | `retriever.py` | Loads `sentence-transformers/all-MiniLM-L6-v2` via `HuggingFaceEmbeddings`, opens persisted `Chroma_db/`, returns retriever with `k=4`. |
| **SQL Data Access** | `sql_tools.py` | Opens `shopsphere.db` in read-only mode (`mode=ro`, `uri=True`) and runs parameterized `SELECT` queries. |
| **Agent Tools** | `tools.py` | Instantiates `retriever` at import time; exposes `search_policy`, `lookup_order`, `lookup_customer_history` via `@tool`. |
| **Agent Orchestrator** | `agent.py` | Builds an `AgentState` graph with PostgreSQL checkpointer, summary/trim node, assistant/tool nodes, and conditional routing. |
| **CLI Frontend** | `main.py` | Reads `input()`, invokes the graph with one new user message and a process-unique thread ID, prints `Copilot:` output. |
| **Web Frontend** | `UI_app.py` | Streamlit app caching `build_agent()` via `@st.cache_resource`, using a session-unique thread ID and storing display history + tool traces in `st.session_state.messages`. |
| **Conversation Database** | `docker-compose.yml` | Local PostgreSQL 16 on host port `5442`; checkpoint data uses the `postgres_data` named volume. |
| **Offline Data Builders** | `SQL.py`, `vector_db.py` | Standalone one-time scripts that build `shopsphere.db` and `Chroma_db/` respectively. |

---

## 3. Backend Execution Flow & Import Chain

Because several modules execute initialization work at **import time**, importing `agent.py` triggers the following initialization chain:

1. `UI_app.py` or `main.py` imports `build_agent, extract_text` from `agent.py`.
2. `agent.py` imports `get_llm` from `llm.py` and `tools` from `tools.py`; PostgreSQL connects during `build_agent()`, while `tools.py` still initializes ChromaDB at import time.
3. `llm.py` imports `config.py` -> `config.py` executes `load_dotenv()` and resolves `BASE` paths.
4. `tools.py` imports `sql_tools` and `get_retriever`, then **immediately runs `retriever = get_retriever()` at module scope**, loading the HuggingFace `all-MiniLM-L6-v2` embedding model into memory and connecting to `Chroma_db/`.
5. `build_agent()` opens the configured PostgreSQL checkpointer, runs its table setup, binds tools to the model, creates `StateGraph(AgentState)`, adds a summarization node, assistant node, and `ToolNode`, routes tool calls with `tools_condition`, and compiles the graph.

---

## 4. Frontend–Backend Interaction (`UI_app.py` & `main.py`)

### Streamlit UI (`UI_app.py`)
- **Agent Caching:** `load_agent()` uses `@st.cache_resource(show_spinner="Loading agent...")` so the agent, LLM client, and HuggingFace embedding model are initialized once per Streamlit server process.
- **Session State:** `st.session_state.messages` stores display entries: `{"role": "user" | "assistant", "content": str, "trace": list | None}`. A separate `thread_id` identifies this browser session to the checkpointer.
- **Payload Construction:** On each user prompt, `UI_app.py` passes only the new user message and `{"configurable": {"thread_id": ...}}`. The graph restores prior state for that thread.
- **Tool Trace Extraction:** The UI finds the latest human message in the returned graph state and extracts following assistant/tool messages, pairing tool calls with matching `ToolMessage` results.
- **Clear Chat:** Deletes the current PostgreSQL thread, creates a new thread ID, and clears visible chat.
- **Error Handling:** Wraps `invoke` in `try/except Exception as e:`, displaying `⚠️ Error: {e}` inline without crashing the Streamlit session.

### Terminal CLI (`main.py`)
- Calls `build_agent()` once at startup and creates a process-unique thread ID.
- Loops on `input("\nYou: ")` and invokes the graph with one new user message; LangGraph restores the conversation state for that thread.
- On `Exception`, prints `[Error] {e}` and continues the loop.

---

## 5. Agent & Tool-Calling Workflow

```mermaid
sequenceDiagram
    autonumber
    actor User as Support Employee
    participant App as UI_app.py / main.py
    participant Agent as LangGraph StateGraph (agent.py)
    participant Gemini as ChatGoogleGenerativeAI (llm.py)
    participant Tools as tools.py
    participant Data as ChromaDB / SQLite
    participant Memory as PostgreSQL checkpointer

    User->>App: Ask question (e.g., "Can SS-ORD-50033 be returned?")
    App->>Agent: invoke({"messages": [new_user_message]}, thread_config)
    Agent->>Memory: Restore thread state and summary
    Agent->>Gemini: SYSTEM_PROMPT + conversation messages + tool schemas

    loop While Gemini requests tool calls
        Gemini-->>Agent: AIMessage with tool_calls (e.g., lookup_order, search_policy)
        Agent->>Tools: Execute requested @tool(args)
        Tools->>Data: Query SQLite (ro) or ChromaDB (k=4)
        Data-->>Tools: Rows (dict) or Document chunks
        Tools-->>Agent: ToolMessage (JSON string or formatted policy text)
        Agent->>Gemini: Append ToolMessage(s) and request next step
    end

    Gemini-->>Agent: Final AIMessage (text or list of content parts)
    Agent-->>App: {"messages": [...full turn messages...]}
    Agent->>Memory: Save updated thread state
    App->>App: extract_text(messages[-1]) (+ extract_tool_trace in UI_app)
    App-->>User: Display answer (and tool trace in Streamlit)
```

---

The graph's `AgentState` stores a rolling summary and recent messages in PostgreSQL under a thread ID. When history grows beyond 60 messages, the LLM summarizes older messages and the graph removes them from active message state, retaining recent messages and the summary. The UI uses one thread per browser session and deletes it on Clear Chat; the CLI uses one thread per process. PostgreSQL state survives app restarts until its thread is deleted.

For local development, `docker-compose.yml` publishes PostgreSQL's container port 5432 as host port 5442 and stores its data in the `postgres_data` named volume. Set `POSTGRES_URI` to a URI matching that service, then run `docker compose up -d postgres` before starting the app.

## 6. RAG Pipeline

The RAG system is split into **offline ingestion** (`vector_db.py`) and **online retrieval** (`retriever.py` + `tools.py`).

```mermaid
flowchart LR
    subgraph Offline ["Offline Ingestion (vector_db.py)"]
        PDF[ShopSphere_Knowledge_Base.pdf] -->|PyPDFLoader| Pages[Load pages & slice :-7]
        Pages -->|RecursiveCharacterTextSplitter<br/>size=500, overlap=70| Chunks[Text Chunks]
        Chunks -->|HuggingFaceEmbeddings<br/>all-MiniLM-L6-v2, normalized| Embed1[Dense Vectors]
        Embed1 -->|Chroma.from_documents| DB[(Chroma_db/)]
    end

    subgraph Online ["Online Retrieval (retriever.py + tools.py)"]
        Q[search_policy query] -->|HuggingFaceEmbeddings<br/>all-MiniLM-L6-v2, normalized| Embed2[Query Vector]
        Embed2 -->|Similarity search k=4| DB
        DB -->|Top 4 Documents| Format["Format: [Source: pageN]\ncontent"]
        Format -->|ToolMessage| Agent[Agent Context]
    end
```

### Key Pipeline Details
- **Chunking:** `chunk_size=500`, `chunk_overlap=70`.
- **Footer bug note:** `vector_db.py` computes `text = re.sub(...)` to strip page footers but never assigns `text` back to `d.page_content`, so footer text remains inside stored chunks.
- **Retrieval count:** Hardcoded `k=4` in `retriever.py` (ignoring `config.TOP_K = 0`).
- **Page numbering:** `PyPDFLoader` uses 0-based `page` metadata, which `search_policy` formats directly as `page{N}`.

---

## 7. SQL Query Execution Flow & Database Architecture

### Execution Flow (`sql_tools.py`)
1. `tools.py` normalizes the incoming ID (`strip().upper()`).
2. `sql_tools._get_conn()` builds a SQLite URI: `f"file:{SQL_DB.as_posix()}?mode=ro"` with `uri=True`, ensuring read-only access at the SQLite driver level.
3. `conn.row_factory = sqlite3.Row` enables dict conversion (`dict(row)`).
4. Queries execute using `?` placeholders:
   - `get_order(order_id)`: single `SELECT * FROM orders WHERE order_id = ?`.
   - `get_customer_history(customer_id)`: queries `customers`, then `orders` (`ORDER BY order_date DESC`), then `tickets` (`ORDER BY created_on DESC`), returning `{"customer": ..., "orders": [...], "tickets": [...]}` or `None` if customer does not exist.
5. `tools.py` serializes the returned Python dict to JSON (`json.dumps(..., ensure_ascii=False, default=str)`).

### Database Schema (`shopsphere.db`)

```mermaid
erDiagram
    customers ||--o{ orders : places
    customers ||--o{ tickets : opens
    orders ||--o{ tickets : references

    customers {
        TEXT customer_id PK "CUST-1001..CUST-1040"
        TEXT name
        TEXT phone
        TEXT email
        TEXT city
        INTEGER is_plus "0 or 1"
        INTEGER supercoins
        TEXT joined_on "ISO date"
    }

    orders {
        TEXT order_id PK "SS-ORD-50001..SS-ORD-50120"
        TEXT customer_id FK
        TEXT item
        TEXT category
        INTEGER amount
        TEXT payment_method
        TEXT city
        TEXT status
        TEXT order_date "ISO date"
        TEXT delivery_date "ISO date or NULL"
    }

    tickets {
        TEXT ticket_id PK "TKT-9001..TKT-9030"
        TEXT customer_id FK
        TEXT order_id FK "nullable in schema"
        TEXT issue_type
        TEXT status "Open / In Progress / Resolved"
        TEXT created_on "ISO date"
        TEXT resolution "nullable"
    }
```

**Indexes in `SQL.py`:**
- `idx_orders_customer` on `orders(customer_id)`
- `idx_tickets_customer` on `tickets(customer_id)`
- `idx_tickets_order` on `tickets(order_id)`

---

## 8. LLM Integration (`llm.py`)

- `get_llm()` returns `ChatGoogleGenerativeAI(model="gemini-3.5-flash", temperature=0, max_retries=2)`.
- Authentication relies on `GOOGLE_API_KEY` loaded into environment variables by `config.load_dotenv()`.
- **Important mismatch:** `llm.py` imports `LLM_MODEL_NAME` and `LLM_TEMPERATURE` from `config.py`, but ignores both in favor of hardcoded arguments (which is currently beneficial because `config.LLM_TEMPERATURE` is set to `4`, though it violates centralized configuration).
