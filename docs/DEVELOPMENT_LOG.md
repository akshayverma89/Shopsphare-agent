# Development Log

Chronological session log for **ShopSphere — Enterprise AI Customer Support Copilot**.
Every AI agent or developer session should append a concise entry here before handoff.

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
