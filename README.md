# 🛍️ ShopSphere Support Copilot

An AI copilot for customer support employees. Instead of searching policy documents and customer records by hand, the agent picks the right source (knowledge base, order database, or a calculator) and combines them into one answer.

> All company data, customers, orders and policies in this project are **fictional** and were created for learning.

<!-- Add a demo GIF or screenshot here -->
<!-- ![Demo](assets/demo.gif) -->

**Live demo:** _add link_ &nbsp;|&nbsp; **Built by:** Akshay

---

## What it can do

- **Answer policy questions** (returns, refunds, shipping, warranty, membership, payments) from a 100-page knowledge base using RAG.
- **Look up exact records**: order status, customer profile, order history and past support tickets from SQLite.
- **Calculate return eligibility in Python**, not with the LLM, so date math is correct every time.
- **Combine sources**, for example "Can order SS-ORD-50033 be returned?" uses the order record, the return-window calculator and the policy conditions together.
- **Admit when data is missing** ("order not found") instead of guessing.
- **Reply in the user's language** (English, Hindi or Hinglish).
- **Show its work**: the Streamlit UI lists every tool the agent used, with inputs and result previews.

## Architecture

```mermaid
flowchart TD
    U[Support employee] --> UI[Streamlit chat UI]
    UI --> A[Gemini agent<br/>LangChain create_agent]
    A -->|policy questions| T1[search_policy]
    A -->|order ID| T2[lookup_order]
    A -->|customer ID| T3[lookup_customer_history]
    A -->|return eligibility| T4[check_return_window]
    T1 --> C[(ChromaDB<br/>policies, FAQs, products)]
    T2 --> S[(SQLite<br/>customers, orders, tickets)]
    T3 --> S
    T4 --> S
```

**Why two databases?**
Policies are long text, so they need meaning-based (vector) search. Orders and customers are exact records, where a lookup like `order_id = 'SS-ORD-50012'` must never return a "similar" order. Each kind of data lives in the store that suits it.

## Tech stack

| Layer | Tools |
|---|---|
| Language | Python |
| LLM | Google Gemini (`langchain-google-genai`) |
| Agent framework | LangChain (`create_agent`, tool calling) |
| Vector database | ChromaDB |
| Embeddings | HuggingFace `sentence-transformers/all-MiniLM-L6-v2` |
| Document processing | PyPDFLoader, RecursiveCharacterTextSplitter |
| Structured database | SQLite |
| UI | Streamlit |
| Config | python-dotenv |

## Project structure

```
Full_Project/
├── config.py            # paths and settings used by every file
├── llm.py               # creates the Gemini chat model
├── retriever.py         # loads Chroma_db and returns a retriever
├── sql_tools.py         # plain Python SQLite functions (read-only, parameterized)
├── tools.py             # LangChain @tool wrappers for the agent
├── agent.py             # agent + system prompt
├── main.py              # terminal chat loop
├── ui.py                # Streamlit UI
├── vector_db.py         # one-time: builds Chroma_db from the PDF
├── create_sql_db.py     # one-time: builds shopsphere.db with sample data
├── ShopSphere_Knowledge_Base.pdf
├── Chroma_db/           # generated
└── shopsphere.db        # generated
```

## Getting started

### 1. Install

```bash
git clone <your-repo-url>
cd Full_Project
pip install -r requirements.txt
```

### 2. Add your Gemini API key

Create an API key in Google AI Studio and put it in a `.env` file:

```
GOOGLE_API_KEY=your-key-here
```

Set the model name in `config.py` (`LLM_MODEL_NAME`). Gemini model names change often, so check the current list in AI Studio. An alias such as `gemini-flash-latest` is a safe default.

### 3. Build the databases (run once)

```bash
python vector_db.py        # creates Chroma_db/
python create_sql_db.py    # creates shopsphere.db
```

If `Chroma_db/` and `shopsphere.db` are already in the repo, you can skip this step.

### 4. Run

```bash
streamlit run ui.py        # web UI
# or
python main.py             # terminal chat
```

## Example questions

**Policy (ChromaDB)**
- What is the return window for fashion items?
- Which payment methods are accepted?
- How long does a refund take for UPI compared to credit cards?

**Orders and customers (SQLite)**
- What is the status of order SS-ORD-50033?
- Show me the past complaints of CUST-1036.

**Multi-tool**
- Can order SS-ORD-50033 be returned?
- Is the customer of SS-ORD-50048 a Plus member, and do they get free return pickup?

**Edge cases**
- What is the status of order SS-ORD-99999? _(should say not found)_
- Give me a recipe for pizza. _(should decline)_

> Order and customer IDs depend on the generated database, so check `shopsphere.db` for valid IDs if an example returns "not found".

## Design decisions

- **Deterministic logic stays out of the LLM.** Days since delivery and the return window are computed in Python (`check_return_window`).
- **Safe database access.** SQLite is opened read-only and every query is parameterized. There is no free-form text-to-SQL.
- **Tool docstrings drive tool choice.** Each tool says when to use it and when not to.
- **Ingestion and runtime are separate.** `vector_db.py` runs once; the app only loads the saved index.
- **One responsibility per file**, so each part can be tested on its own (`python retriever.py`, `python sql_tools.py`, ...).

## Known limitations

- The return windows are stored in `sql_tools.py` as well as in the policy PDF, so a policy change needs both to be updated.
- Retrieval uses plain vector search. Exact codes such as coupon names may be missed.
- The embedding model is English-focused, so Hindi policy questions rely on the agent translating the query.
- On the free Gemini tier, rate limits apply and multi-step agent calls can hit them quickly.
- There is no authentication or per-user access control, since this is a demo.

## Roadmap

- [ ] Evaluation set (30 questions) to measure retrieval and answer accuracy
- [ ] Hybrid search (BM25 + vectors)
- [ ] Multilingual embedding model
- [ ] Move policy windows into a database table
- [ ] Logging and tracing of tool calls
- [ ] Ticket creation tool with human approval

## Deployment

The app can be hosted for free on Streamlit Community Cloud or Hugging Face Spaces. Add `GOOGLE_API_KEY` in the platform's **Secrets** settings and never commit it to the repo.

## Disclaimer

This is a learning project. All data is fictional, and any resemblance to real people, orders or company policies is coincidental.