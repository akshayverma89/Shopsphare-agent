# Changelog

All notable changes to **ShopSphere — Enterprise AI Customer Support Copilot** are documented in this file.

New development sessions should **append** new dated entries at the top (below this header) rather than overwriting previous history. Never fabricate past changes or test results.

### [2026-12-15] - Start Local PostgreSQL Service

**Changed:**
- Added a named `postgres_data` volume to `docker-compose.yml` so PostgreSQL checkpoint data survives container replacement.
- Documented the local PostgreSQL startup command and port `5442` in README and architecture/project context.

**Verification:**
- Started Docker Desktop and ran `docker compose up -d postgres` successfully.
- `Test-NetConnection 127.0.0.1 -Port 5442 -InformationLevel Quiet` returned `True`.
- `docker compose exec -T postgres pg_isready -U postgres -d postgres` reported that PostgreSQL is accepting connections.

### [2026-12-15] - PostgreSQL Conversation Memory and Summarization

**Changed:**
- Replaced `InMemorySaver` with `PostgresSaver`, configured by `POSTGRES_URI`; checkpoint tables are initialized during graph creation.
- Added a rolling summary field to graph state. When message history exceeds 60, Gemini summarizes older messages and the graph removes them from active message context while retaining the recent window.
- Added `delete_conversation()` and made Streamlit Clear Chat delete that thread's saved PostgreSQL checkpoints before resetting the UI session.
- Added `langgraph-checkpoint-postgres` and `psycopg[binary]`; documented PostgreSQL setup and the memory lifecycle in README and `docs/`.

**Verification:**
- `python -m py_compile config.py agent.py main.py UI_app.py` passed; `git diff --check` passed.
- `config.POSTGRES_URI` is not configured in the available environment. Agent import also fails because `langchain_core` is not installed, so PostgreSQL setup, summarization, deletion, and Streamlit runtime were not exercised.

### [2026-12-15] - Add Bounded Short-Term Conversation Memory

**Changed:**
- Compiled the LangGraph with `InMemorySaver` and added a history-trimming node that retains the latest 10 user turns with their complete tool messages.
- Added a unique thread ID per Streamlit session and per CLI process; the UI Clear Chat action starts a fresh thread.
- Updated the CLI and Streamlit UI to submit only the new user message and thread configuration, and updated UI trace extraction for checkpointed state.
- Updated README and architecture, project context, TODO, and development log documentation. No new dependency was needed because `langgraph` is already listed.

**Verification:**
- `python -m py_compile agent.py main.py UI_app.py` passed.
- `git diff --check` passed.
- `python -c "import agent; print('agent import ok')"` could not run past import because `langchain_core` is not installed. The graph and Streamlit runtime could not be exercised.

### [2026-12-15] - Replace Agent Builder with Explicit LangGraph Workflow

**Changed:**
- Replaced `langchain.agents.create_agent()` in `agent.py` with a compiled `StateGraph(MessagesState)` containing an assistant node, `ToolNode`, and conditional tool routing.
- Kept the `build_agent()` and `{"messages": ...}` invocation interfaces used by the Streamlit UI and CLI.
- Format the current date inside the assistant node for each model call.
- Updated project context, architecture, and TODO notes to describe graph state and the remaining cross-turn checkpointer work.

**Verification:**
- `python -m py_compile agent.py` passed.
- `python -c "import agent; print('agent import ok')"` failed with `ModuleNotFoundError: No module named 'langchain_core'`; the available Python environment lacks the runtime dependencies. Streamlit was not launched.

---

### [2026-12-09] - Baseline Codebase Audit & AI Agent Handoff Documentation

**Added:**
- `AGENTS.md` — Persistent instructions, coding standards, security/database rules, and handoff protocol for AI coding agents.
- `docs/PROJECT_CONTEXT.md` — Complete verified project overview, module inventory, business rules, and known issues.
- `docs/ARCHITECTURE.md` — Verified system architecture, execution flows, RAG pipeline, SQLite schema, and Mermaid diagrams matching actual code.
- `docs/CHANGELOG.md` — Initial baseline changelog.
- `docs/DEVELOPMENT_LOG.md` — Initial session log for codebase inspection and documentation setup.
- `docs/TODO.md` — Prioritized technical debt, bug fixes, security, testing, and roadmap items.
- `requirements.txt` — Initial project dependency list generated from codebase imports (`langchain>=1.0.0`, `langchain-core`, `langchain-community`, `langchain-text-splitters`, `langchain-google-genai`, `langchain-chroma`, `chromadb`, `langchain-huggingface`, `sentence-transformers`, `pypdf`, `streamlit`, `python-dotenv`, plus user-added `langgraph` and `langsmith`).

**Modified:**
- `README.md` — Updated to align documentation with actual file names (`UI_app.py`, `SQL.py`), actual implemented tools (`search_policy`, `lookup_order`, `lookup_customer_history`), current limitations, and links to `AGENTS.md` and `docs/`.

**Fixed:**
- Documentation drift in `README.md` where `ui.py`, `create_sql_db.py`, and an unimplemented `check_return_window` tool were previously described as active.

**Files Affected:**
- `AGENTS.md`
- `README.md`
- `docs/PROJECT_CONTEXT.md`
- `docs/ARCHITECTURE.md`
- `docs/CHANGELOG.md`
- `docs/DEVELOPMENT_LOG.md`
- `docs/TODO.md`
- `requirements.txt` (created prior to this documentation pass and subsequently edited by user)

**Testing:**
- No Python code or runtime commands were executed during this documentation pass (local `.venv` contains an empty `site-packages` directory and points to an external Python binary outside workspace permissions). All findings are based on static inspection of every file in the repository.

**Notes:**
- Baseline codebase originates from git commit `fc39e24` (`chore: backup current ShopSphere version`) containing: `agent.py`, `config.py`, `llm.py`, `main.py`, `retriever.py`, `SQL.py`, `sql_tools.py`, `tools.py`, `UI_app.py`, `vector_db.py`, `ShopSphere_Knowledge_Base.pdf`, `shopsphere.db`, `Chroma_db/` (gitignored), `.gitignore`, and `.env` (gitignored, not read).
- No application Python source files or databases were modified in this baseline documentation session.
