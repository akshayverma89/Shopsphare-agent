# AGENTS.md — AI Coding Agent Instructions for ShopSphere

> **Mandatory Entry Point:** Every AI coding agent joining this repository **must read this file completely before exploring code edits or making changes.**

This repository contains **ShopSphere — Enterprise AI Customer Support Copilot**, a multi-tool RAG + SQL customer support assistant built with Python, LangChain, Google Gemini, ChromaDB, SQLite, and Streamlit.

Because development is shared across multiple AI coding agents and sessions without shared chat history, all persistent context lives in this file and the `docs/` directory.

---

## 1. Agent Role & Responsibilities

As an AI coding agent working on ShopSphere, you are responsible for:

1. **Reading persistent project context first** before forming plans or writing code.
2. **Treating actual source code as the single source of truth**—never assume a feature documented in prose or UI labels is implemented in code until you inspect the Python file.
3. **Preserving application stability** across both entry points ([UI_app.py](UI_app.py) and [main.py](main.py)) and standalone module scripts.
4. **Maintaining documentation parity** so the next agent can pick up seamlessly from `AGENTS.md` and `docs/`.

---

## 2. Mandatory Project Exploration & Reading Order

At the start of any new session, read files in this exact order before modifying code:

1. `AGENTS.md` (this file)
2. `docs/PROJECT_CONTEXT.md` — system overview, module inventory, current status, and known bugs
3. `docs/ARCHITECTURE.md` — execution flows, tool wiring, RAG pipeline, and database schema
4. `docs/DEVELOPMENT_LOG.md` — most recent session notes, blockers, and suggested next steps
5. `docs/TODO.md` — prioritized issues and roadmap
6. `docs/CHANGELOG.md` — recent changes and verification status
7. **Target source files** directly relevant to your task (`config.py`, `llm.py`, `retriever.py`, `sql_tools.py`, `tools.py`, `agent.py`, `main.py`, `UI_app.py`, `SQL.py`, `vector_db.py`)

Do **not** rely solely on `README.md` or comments when planning code changes. Always verify symbol names, imports, and side effects in the actual `.py` files.

---

## 3. Coding Standards

- **Configuration centralization:** Place paths, model names, temperatures, and retrieval parameters (`TOP_K`) in `config.py`. Avoid hardcoding configuration values inside `llm.py`, `retriever.py`, `SQL.py`, or `vector_db.py`.
- **Import safety:** Avoid executing heavy side effects (loading embedding models, rebuilding SQLite databases, ingesting PDFs) at module import time. Guard script entry points with `if __name__ == "__main__":`.
- **Resource management:** Use context managers (`with sqlite3.connect(...) as conn:` or `try/finally`) for database connections so connections are closed even on exceptions.
- **Tool docstrings:** LangChain tool selection depends heavily on tool names, type hints, and docstrings in `tools.py`. Keep tool docstrings concise, explicit about when to use and when *not* to use the tool, and synchronized with `SYSTEM_PROMPT` in `agent.py` and `TOOL_LABELS` in `UI_app.py`.
- **Deterministic logic over LLM guessing:** Date arithmetic, eligibility windows, and exact record lookups should be implemented in Python/SQL rather than delegated to LLM reasoning.
- **Language & style:** Keep functions small, single-purpose, and clearly typed (`str`, `dict | None`, etc.). Preserve existing comments unless they become factually incorrect due to your changes.

---

## 4. Rules Before Modifying Existing Code

1. **Trace all callers and consumers** across the repo before renaming files, functions, or tool outputs.
   - Example: `agent.py` is imported by both `main.py` and `UI_app.py`.
   - Example: `config.py` is imported by `llm.py`, `retriever.py`, and `sql_tools.py`.
2. **Check `UI_app.py` trace assumptions:** `UI_app.py` slices `result["messages"][len(payload):]` to build the tool execution trace. Any change to `agent.py` message structure or state format must be tested against `extract_tool_trace()` in `UI_app.py`.
3. **Check `extract_text()` compatibility:** Gemini responses may return `message.content` as either a `str` or a `list` of content parts (`dict` with `"text"` key). Keep `extract_text()` compatible with both formats.
4. **Do not silently mask broken config:** Check `config.py` vs. `llm.py` and `retriever.py` before assuming config edits take effect (see `docs/PROJECT_CONTEXT.md` for currently overridden settings).

---

## 5. Rules for Adding New Features

1. **Check `docs/TODO.md` first** to avoid duplicating planned designs or missing prerequisite bug fixes.
2. **Follow the existing layered structure:**
   - Pure database queries / deterministic Python calculations -> `sql_tools.py` (or a dedicated domain module)
   - LangChain `@tool` wrappers -> `tools.py` (and add to `tools` list)
   - Agent wiring & `SYSTEM_PROMPT` rules -> `agent.py`
   - UI labels & display -> `UI_app.py` (`TOOL_LABELS` dictionary)
   - CLI entry -> `main.py`
3. **Update `requirements.txt`** whenever a new third-party package is imported.
4. **Keep `README.md` and `docs/` synchronized** with what was *actually* built—never document unimplemented features as live.

---

## 6. Testing Requirements

> **Current Reality:** There is currently **no automated test suite** (`pytest`, `unittest`, or evaluation harness) in this repository.

When modifying or adding code:

1. **Run module-level smoke checks** where applicable (`python config.py`, `python sql_tools.py`, `python retriever.py`, `python tools.py`, `python llm.py`, `python agent.py`) if a valid Python environment and API key are configured.
2. **Test both UI and CLI entry points** when changing `agent.py`, `tools.py`, `llm.py`, or `retriever.py`:
   - CLI: `python main.py`
   - Web UI: `streamlit run UI_app.py`
3. **Add unit tests** (e.g., under a new `tests/` directory using `pytest` or `unittest`) when implementing deterministic logic such as return-window calculators or SQL query helpers.
4. **Honest reporting rule:** Never report a test or check as passing unless you actually executed it after your final edit and observed the output. If an environment or API key is unavailable, explicitly report what was **not** run.

---

## 7. Security Requirements

1. **Never read, print, log, commit, or document secret values from `.env`**, especially `GOOGLE_API_KEY`. Only refer to environment variable **names** in documentation and code.
2. **Verify `.gitignore`** includes `.env`, `.venv/`, `venv/`, `__pycache__/`, and local vector DB artifacts before committing.
3. **Preserve read-only SQLite access:** `sql_tools.py` opens `shopsphere.db` with `mode=ro` (`uri=True`) and parameterized queries (`?` placeholders). **Never** introduce unparameterized string interpolation into SQL queries or grant write access to agent tools without explicit authorization and validation.
4. **No free-form text-to-SQL:** The agent must only invoke fixed, parameterized lookup tools.
5. **Do not expose internal stack traces or secrets in production UIs** (note: `UI_app.py` and `main.py` currently display raw `Exception` messages to the user; treat improving this as a security/UX task).

---

## 8. Database Modification Precautions

There are two persistent data stores in this project:

1. **SQLite (`shopsphere.db`)** — Generated by `SQL.py` (currently tracked in git).
   - **Warning:** Running `SQL.py` **deletes and recreates `shopsphere.db` from scratch** using `random.seed(7)` and a hardcoded `TODAY = date(2026, 9, 30)`!
   - Do **not** run `SQL.py` unless you intend to regenerate sample data, and check whether `shopsphere.db` has deliberate state before overwriting it.
2. **ChromaDB (`Chroma_db/`)** — Generated by `vector_db.py` from `ShopSphere_Knowledge_Base.pdf` (gitignored).
   - **Warning:** `vector_db.py` runs ingestion at **module import time** (no `__main__` guard), uses relative paths (`"Full_Project/ShopSphere_Knowledge_Base.pdf"` and `"Chroma_db"`), and calls `Chroma.from_documents(...)` without clearing existing embeddings—re-running it against an existing `Chroma_db/` will **duplicate chunks**!
   - Never run `vector_db.py` casually or import it from runtime code.

---

## 9. Documentation Update Requirements

Update documentation as part of every meaningful task:

| File | When to Update |
|---|---|
| `docs/CHANGELOG.md` | Every task that adds, modifies, or fixes code, dependencies, data schemas, or project documentation. Append a new dated entry; never overwrite history. |
| `docs/DEVELOPMENT_LOG.md` | At the end of every work session, recording objective, work done, decisions, issues, and next steps. |
| `docs/TODO.md` | Whenever an issue is discovered, resolved, or reprioritized. Move completed items out or clearly mark them done with context. |
| `docs/PROJECT_CONTEXT.md` | Whenever modules, tools, dependencies, environment variables, or known issues change. |
| `docs/ARCHITECTURE.md` | Whenever execution flows, agent wiring, tools, RAG pipeline, or database schemas change. |
| `README.md` | Whenever setup steps, entry-point commands, features, tech stack, or user-facing limitations change. |

---

## 10. Git Workflow Instructions

1. Run `git status` before and after your changes to confirm no unintended files (`.env`, `.venv`, temporary files, regenerated DBs) are staged or modified.
2. Keep commits focused and descriptive (e.g., `fix: wire config settings into llm and retriever`, `feat: add deterministic check_return_window tool`).
3. Never commit `.env`, API keys, or local `.venv/` directories.
4. Check `git diff` before committing to verify code quality and documentation consistency.

---

## 11. Final Task Reporting Format

At the conclusion of every coding or documentation task, report clearly to the user:

1. **Summary of changes** made (files created, modified, or deleted).
2. **Verification performed** — exact commands run, observed outputs, and explicit note of anything *not* tested (e.g., live LLM calls when API quota/env is unavailable).
3. **Updated/Remaining issues** discovered during the work.
4. **Recommended next step** for the user or next AI agent.

---

## 12. Agent Handoff Requirements

Before finishing any session, ensure the next AI agent can start cold without this conversation:

1. Append a new session entry to `docs/DEVELOPMENT_LOG.md` (with remaining tasks and concrete next steps).
2. Append a new entry to `docs/CHANGELOG.md` if code, configuration, dependencies, or documentation changed.
3. Update `docs/TODO.md` if issues were fixed or newly uncovered.
4. Confirm that `AGENTS.md`, `docs/PROJECT_CONTEXT.md`, and `docs/ARCHITECTURE.md` still match the actual code on disk.
