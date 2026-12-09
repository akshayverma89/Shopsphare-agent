# ShopSphere — Project Roadmap & TODO

> **Status Legend:** Everything listed below represents **open work, existing bugs, or proposed improvements** derived from the `2026-12-09` codebase inspection. Planned features are **not** implemented yet.

---

## 1. Current Issues (Verified Bugs & Code Drift)

- [ ] **Fix `config.py` <-> `llm.py` / `retriever.py` disconnect:**
  - `config.py` sets `LLM_TEMPERATURE = 4` (invalid for Gemini) and `TOP_K = 0`.
  - `llm.py` imports `LLM_MODEL_NAME` and `LLM_TEMPERATURE` but hardcodes `model="gemini-3.5-flash"` and `temperature=0`.
  - `retriever.py` imports `TOP_K`, `SQL_DB`, `PDF_PATH` unused and hardcodes `k=4`.
- [ ] **Verify Gemini model identifier (`gemini-3.5-flash`):** Confirm whether `"gemini-3.5-flash"` works against Google AI Studio / `langchain-google-genai` or update `LLM_MODEL_NAME` (e.g., to an active Gemini Flash model ID).
- [ ] **Resolve `check_return_window` mismatch:** `UI_app.py` (`TOOL_LABELS` and sidebar) advertises a Python return-window calculator that does not exist in `tools.py` or `sql_tools.py`. Either implement it or remove the stale UI copy.
- [ ] **Fix `vector_db.py` bugs:**
  - Replace hardcoded `"Full_Project/ShopSphere_Knowledge_Base.pdf"` and `"Chroma_db"` with `config.PDF_PATH` and `config.CHROMA_DIR`.
  - Assign cleaned regex output back to `d.page_content = text` (currently a no-op).
  - Wrap script logic in `if __name__ == "__main__":` and handle/reset existing `Chroma_db/` to avoid duplicate chunks on re-run.
  - Review whether `docs = docs[:-7]` is intentional or fragile if PDF page count changes.
- [ ] **Fix `SQL.py` script safety:** Guard execution with `if __name__ == "__main__":` and use `config.SQL_DB` instead of relative `"shopsphere.db"`.
- [ ] **Fix 0-indexed PDF page citations:** `tools.py` outputs `[Source: page{d.metadata.get('page')}]` using 0-based `PyPDFLoader` page numbers (`page0` instead of `page 1`).
- [ ] **Fix stale `date.today()` in `agent.py`:** `SYSTEM_PROMPT` formats `date.today().isoformat()` once at import time instead of per-request or via a deterministic tool.
- [ ] **Close SQLite connections safely:** Wrap queries in `sql_tools.py` with `try/finally` or `with _get_conn() as conn:` so connections close on errors.
- [ ] **Update deprecated Streamlit flag:** Replace `use_container_width=True` in `UI_app.py` (lines 77, 80) with the current Streamlit sizing parameter.
- [ ] **Repair/populate `.venv`:** Reinstall dependencies from `requirements.txt` in a working local virtual environment and verify runtime execution.

---

## 2. Immediate Priorities

- [ ] **Implement deterministic `check_return_window` tool:** Compute days since `delivery_date` and compare against category return windows (including Plus membership rules) in Python (`sql_tools.py` / `tools.py`) rather than relying on LLM arithmetic.
- [ ] **Centralize policy/return-window rules:** Avoid duplicating return-window numbers between `ShopSphere_Knowledge_Base.pdf` and Python code (e.g., store policy table in SQLite or config).
- [ ] **Defer heavy import-time initialization:** Move `retriever = get_retriever()` in `tools.py` into lazy initialization (`@lru_cache` or helper getter) so importing `tools` does not immediately load HuggingFace/ChromaDB.
- [ ] **Pin tested versions in `requirements.txt`:** Once `.venv` is working and verified, pin compatible dependency versions (`pip freeze` / tested bounds) for reproducible installs.

---

## 3. Production Readiness

- [ ] **Structured logging & observability:** Replace `print()` calls and raw UI exception strings with Python `logging` and optional LangSmith tracing configuration.
- [ ] **Graceful error handling:** Map Gemini rate-limit (`429`), auth, and DB errors to friendly user messages instead of exposing raw `Exception` strings in `UI_app.py` and `main.py`.
- [ ] **Health check / startup validation:** Validate `GOOGLE_API_KEY`, `shopsphere.db` existence, and non-empty `Chroma_db/` on startup with actionable error messages.
- [ ] **Multi-turn tool-call state management:** Consider using a LangGraph checkpointer or preserving structured message types rather than reconstructing plain `{role, content}` text dicts each turn.
- [ ] **Sync synthetic dataset dates:** Update `SQL.py` (`TODAY`) or generate relative dates so sample orders remain realistic for return-window demos.

---

## 4. Security Improvements

- [ ] **Authentication & access control:** Add user login / session auth before deploying `UI_app.py` beyond local demo use.
- [ ] **Input validation & length limits:** Bound user prompt size and sanitize order/customer ID formats before tool invocation.
- [ ] **Prompt injection defenses:** Add output/tool-call guardrails and ensure system prompts cannot be overridden via user chat or retrieved documents.
- [ ] **Rate limiting & cost controls:** Add per-session request throttling to protect Gemini API quota.
- [ ] **Verify `shopsphere.db` git tracking policy:** Decide whether sample `shopsphere.db` should remain committed or be generated at setup time (currently tracked in git, unlike `Chroma_db/`).

---

## 5. Performance Improvements

- [ ] **Hybrid search (BM25 + Dense Vector):** Combine keyword search with ChromaDB vector similarity so exact terms (coupon codes, SKUs, acronyms like `ARN` / `COD`) retrieve reliably.
- [ ] **Multilingual embeddings:** Evaluate replacing `all-MiniLM-L6-v2` with a multilingual embedding model so Hindi/Hinglish queries retrieve accurately without LLM translation overhead.
- [ ] **Connection/model caching & streaming:** Stream Gemini token responses into `UI_app.py` (`st.write_stream`) to reduce perceived latency.

---

## 6. Testing and Evaluation

- [ ] **Add unit tests (`tests/`):**
  - `sql_tools.py` tests (valid/invalid `order_id`, `customer_id`, read-only enforcement).
  - `tools.py` tests (mocked retriever, ID normalization, JSON output format).
  - `agent.py` `extract_text()` tests (string vs. list-of-dicts Gemini payloads).
  - Deterministic `check_return_window` edge-case tests (once implemented).
- [ ] **Build RAG & Agent evaluation dataset:** Create a golden benchmark set (e.g., 30+ questions covering policy, SQL, multi-tool, Hindi/Hinglish, and negative/not-found cases) to measure retrieval recall and answer accuracy.
- [ ] **Add linting & CI checks:** Configure `ruff` / `pytest` in CI to catch regressions automatically.

---

## 7. Future Enhancements

- [ ] **Human-in-the-loop ticket creation / update tool:** Allow support employees to create or update support tickets with explicit confirmation before DB writes.
- [ ] **Policy PDF management workflow:** Automate safe re-indexing when `ShopSphere_Knowledge_Base.pdf` changes (collection versioning or atomic rebuild).
- [ ] **Admin/analytics view:** Track common customer issues, unresolved queries, and tool-usage latency.
