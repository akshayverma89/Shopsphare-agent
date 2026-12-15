# Development Log

Chronological session log for **ShopSphere — Enterprise AI Customer Support Copilot**.
Every AI agent or developer session should append a concise entry here before handoff.

## Session 5 — 2026-12-15

**Objective:** Resolve PostgreSQL connection refusal on `localhost:5442`.

**Work Completed:**
- Confirmed the Compose PostgreSQL service maps container port 5432 to host port 5442 and that Docker Desktop was stopped.
- Started Docker Desktop and the project PostgreSQL container.
- Added the `postgres_data` named volume so checkpoint data survives container replacement.
- Documented the local start command and port in README and project architecture/context.

**Verification:**
- `docker compose up -d postgres` succeeded.
- `Test-NetConnection 127.0.0.1 -Port 5442 -InformationLevel Quiet` returned `True`.
- `docker compose exec -T postgres pg_isready -U postgres -d postgres` reported the server is accepting connections.
- This environment still lacks `langchain_core` and has no `POSTGRES_URI` configured, so an app-level checkpoint write was not run.

---

## Session 4 — 2026-12-15

**Objective:** Move short-term memory to PostgreSQL and summarize older context beyond a 60-message window.

**Work Completed:**
- Replaced the in-memory checkpointer with LangGraph `PostgresSaver`, configured by `POSTGRES_URI`, and initialize its checkpoint schema when building the graph.
- Added rolling summary state. Once history exceeds 60 messages, Gemini summarizes older messages and the graph removes them from active message state.
- Added PostgreSQL thread deletion to the UI Clear Chat action, as requested.
- Added PostgreSQL checkpointer and Psycopg dependencies and updated README plus project context, architecture, TODO, and changelog.

**Verification / Remaining Work:**
- `python -m py_compile config.py agent.py main.py UI_app.py` and `git diff --check` passed.
- `config.POSTGRES_URI` is unset, and importing `agent` fails because `langchain_core` is not installed. PostgreSQL setup, Gemini summarization, thread deletion, CLI, and Streamlit could not be run.
- Ensure each deployment sets `POSTGRES_URI` without committing credentials. PostgreSQL data remains until Clear Chat deletes the thread or an administrator removes it.

---

## Session 3 — 2026-12-15

**Objective:** Add simple, bounded short-term conversation memory using LangGraph state.

**Work Completed:**
- Compiled the graph with an in-memory checkpointer and added a trim node that retains the latest 10 user turns with their complete assistant/tool messages.
- Assigned a unique thread ID to each Streamlit browser session and CLI process. Clearing the UI chat starts a fresh thread.
- Updated both callers to send only the new user message, and adjusted tool trace extraction to read the current turn from checkpointed graph state.
- Updated README and project documentation. `langgraph` was already listed in `requirements.txt`.

**Verification / Remaining Work:**
- `python -m py_compile agent.py main.py UI_app.py` passed, as did `git diff --check`.
- Importing `agent` failed with `ModuleNotFoundError: No module named 'langchain_core'`; install project requirements before runtime/UI checks.
- Memory is intentionally process-local and lost on app restart. No durable checkpointer is configured.

---

## Session 2 — 2026-12-15

**Objective:** Replace the `create_agent()` implementation in `agent.py` with explicit LangGraph graph functionality and state.

**Work Completed:**
- Built a `StateGraph(MessagesState)` with an assistant node, `ToolNode`, `tools_condition` routing, and a tools-to-assistant loop.
- Preserved `build_agent()`, the `messages` invocation/result shape, and Gemini text extraction for `UI_app.py` and `main.py`.
- Moved current-date formatting into the assistant node so it is refreshed per model call.
- Updated architecture, project context, TODO, and changelog documentation.

**Verification / Remaining Work:**
- `python -m py_compile agent.py` passed under Python 3.13.9.
- `python -c "import agent; print('agent import ok')"` failed with `ModuleNotFoundError: No module named 'langchain_core'`. Dependencies are missing from the available environment, so Streamlit could not be started or verified.
- Cross-turn state still depends on caller-supplied history; a persistent checkpointer would require per-session thread IDs and preserving structured messages in the UI/CLI.
- The earlier UI loading failure was not isolated to a specific startup traceback. If UI startup still fails, capture its Streamlit console error; imports of `tools.py` still initialize the retriever at module load.

---

## Session 1 — 2026-12-09

**Objective:**
Perform a complete, read-only inspection of the ShopSphere repository and establish persistent AI agent handoff documentation (`AGENTS.md`, `docs/*`, updated `README.md`) without modifying application code or databases.

**Work Completed:**
1. Audited the entire workspace structure, git history (`fc39e24`), `.gitignore`, `requirements.txt`, `Chroma_db/` directory contents, and all 10 Python files (`agent.py`, `config.py`, `llm.py`, `main.py`, `retriever.py`, `SQL.py`, `sql_tools.py`, `tools.py`, `UI_app.py`, `vector_db.py`) plus `README.md`.
2. Verified actual vs. documented behavior and uncovered key discrepancies and bugs:
   - `README.md` referenced non-existent `ui.py` and `create_sql_db.py` (actual files are `UI_app.py` and `SQL.py`).
   - `UI_app.py` (`TOOL_LABELS` / sidebar) and `README.md` advertised `check_return_window`, which is **not implemented** anywhere in `tools.py` or `sql_tools.py`.
   - `config.py` defines `LLM_TEMPERATURE = 4`, `TOP_K = 0`, and `LLM_MODEL_NAME = "gemini-3.5-flash"`, while `llm.py` and `retriever.py` ignore them and hardcode `temperature=0`, `model="gemini-3.5-flash"`, and `k=4`.
   - `vector_db.py` uses a mismatched relative path (`Full_Project/ShopSphere_Knowledge_Base.pdf`), has a no-op footer regex (`text = re.sub(...)` never assigned back to `d.page_content`), and runs ingestion at import time without an `if __name__ == "__main__":` guard.
   - `SQL.py` runs destructive DB recreation at import time using a hardcoded `TODAY = date(2026, 9, 30)`.
   - `agent.py` freezes `date.today().isoformat()` at import time in `SYSTEM_PROMPT`.
3. Created `AGENTS.md`, `docs/PROJECT_CONTEXT.md`, `docs/ARCHITECTURE.md`, `docs/CHANGELOG.md`, `docs/DEVELOPMENT_LOG.md`, and `docs/TODO.md`.
4. Updated `README.md` to accurately reflect the current codebase and link to the new documentation system.

**Files Created / Modified:**
- Created: `AGENTS.md`
- Created: `docs/PROJECT_CONTEXT.md`
- Created: `docs/ARCHITECTURE.md`
- Created: `docs/CHANGELOG.md`
- Created: `docs/DEVELOPMENT_LOG.md`
- Created: `docs/TODO.md`
- Modified: `README.md`
*(Note: No `.py` files, `.env`, `shopsphere.db`, or `Chroma_db/` files were modified.)*

**Decisions Made:**
- Treated actual Python source code as the ground truth and removed false claims of an implemented `check_return_window` tool from `README.md` and architecture diagrams.
- Avoided reading `.env` contents to ensure zero exposure of `GOOGLE_API_KEY` or other secrets.
- Left `UI_app.py`'s unused `TOOL_LABELS["check_return_window"]` entry untouched (since source code edits were prohibited in this phase) and logged it in `docs/TODO.md`.

**Issues Encountered:**
- The workspace `.venv/` directory currently has an empty `site-packages` folder and its `pyvenv.cfg` / `python.exe` points to `C:\Users\admin\anaconda3\python.exe`, which is outside sandbox permissions (`Access is denied`). Therefore, live Python execution, package version checks, and Gemini API calls (including verifying `"gemini-3.5-flash"` availability) could not be run in this session.

**Remaining Tasks:**
- Install `requirements.txt` in a working Python environment and smoke-test all modules (`config.py`, `sql_tools.py`, `retriever.py`, `llm.py`, `tools.py`, `agent.py`, `UI_app.py`, `main.py`).
- Fix configuration wiring (`config.py` <-> `llm.py` / `retriever.py`) and verify a valid Gemini model name.
- Implement deterministic `check_return_window` tool (or remove stale UI references if deferred).
- Fix `vector_db.py` bugs (paths, regex assignment, `__main__` guard) and `SQL.py` `__main__` guard.

**Suggested Next Steps:**
1. Activate/repair `.venv` and install dependencies from `requirements.txt`.
2. Verify `.env` contains a valid `GOOGLE_API_KEY` and test `python llm.py` to confirm whether `"gemini-3.5-flash"` is valid or needs updating to a current Gemini model ID in `config.py` + `llm.py`.
3. Address the **Current Issues** and **Immediate Priorities** listed in `docs/TODO.md`, starting with fixing `config.py` / `llm.py` / `retriever.py` wiring and implementing the deterministic `check_return_window` tool with unit tests.
