# Changelog

All notable changes to **ShopSphere — Enterprise AI Customer Support Copilot** are documented in this file.

New development sessions should **append** new dated entries at the top (below this header) rather than overwriting previous history. Never fabricate past changes or test results.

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
