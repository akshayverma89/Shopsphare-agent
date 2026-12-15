from uuid import uuid4
import os
import streamlit as st

from agent import build_agent, delete_conversation, extract_text

api_key = st.secrets.get(
    "GOOGLE_API_KEY",
    os.getenv("GOOGLE_API_KEY")
)
TOOL_LABELS = {
    "search_policy": "📚 Knowledge Base (ChromaDB)",
    "lookup_order": "🗄️ Order lookup (SQLite)",
    "lookup_customer_history": "👤 Customer history (SQLite)",
    "check_return_window": "🧮 Return window calculator (Python)",
}

SAMPLE_QUESTIONS = [
    "What is the return window for fashion items?",
    "What is the status of order SS-ORD-50033?",
    "Can order SS-ORD-50033 be returned?",
    "Show me the past complaints of CUST-1036",
    "What are the benefits of ShopSphere Plus membership?",
    "What is the COD limit?"
]

st.set_page_config(page_title="ShopSphere Support Copilot", page_icon="🛍️", layout="wide")


@st.cache_resource(show_spinner="Loading agent...")
def load_agent():
    return build_agent()


def extract_tool_trace(new_messages):
    """Agent ne kaunse tools kis input ke saath chalaye, wo nikaalo."""
    trace, by_id = [], {}
    for m in new_messages:
        for tc in getattr(m, "tool_calls", None) or []:
            item = {"name": tc["name"], "args": tc["args"], "result": ""}
            trace.append(item)
            by_id[tc["id"]] = item
        if getattr(m, "type", "") == "tool":
            item = by_id.get(getattr(m, "tool_call_id", None))
            if item:
                item["result"] = str(m.content)[:600]
    return trace


def show_trace(trace):
    if not trace:
        return
    with st.expander(f"🔧 Tools used ({len(trace)})"):
        for t in trace:
            st.markdown(f"**{TOOL_LABELS.get(t['name'], t['name'])}**")
            st.code(str(t["args"]), language="json")
            if t["result"]:
                st.caption("Result preview")
                st.code(t["result"], language="json")


# ---------------- Session state ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []      # {"role", "content", "trace"}
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid4())

# ---------------- Sidebar ----------------
with st.sidebar:
    st.title("🛍️ ShopSphere Copilot")
    st.caption("AI copilot for customer support employees")

    st.markdown("**How it works**")
    st.markdown(
        "- 📚 **ChromaDB**: policies, FAQs, product info (RAG)\n"
        "- 🗄️ **SQLite**: orders, customers, tickets\n"
        "- 🧮 **Python tool**: return-window calculation\n"
        "- 🤖 **Gemini agent** picks the right tool"
    )

    st.markdown("**Try these**")
    for q in SAMPLE_QUESTIONS:
        if st.button(q, use_container_width=True):
            st.session_state.queued = q

    if st.button("🗑️ Clear chat", use_container_width=True):
        try:
            delete_conversation(st.session_state.thread_id)
        except Exception:
            st.error("Could not delete the saved conversation. Check the PostgreSQL connection.")
        else:
            st.session_state.messages = []
            st.session_state.thread_id = str(uuid4())
            st.rerun()

    st.caption("All data in this demo is fictional.")

# ---------------- Main chat ----------------
st.header("Customer Support Copilot")
st.caption("Ask about policies, a specific order (SS-ORD-5xxxx) or a customer (CUST-10xx). Hindi, English Or Hinglish.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant":
            show_trace(msg.get("trace"))

prompt = st.chat_input("Ask...")
if "queued" in st.session_state:
    prompt = st.session_state.pop("queued")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt, "trace": None})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                config = {"configurable": {"thread_id": st.session_state.thread_id}}
                result = load_agent().invoke(
                    {"messages": [{"role": "user", "content": prompt}]},
                    config=config,
                )
                answer = extract_text(result["messages"][-1])
                graph_messages = result["messages"]
                last_user_index = next(
                    (i for i in range(len(graph_messages) - 1, -1, -1)
                     if getattr(graph_messages[i], "type", "") == "human"),
                    len(graph_messages) - 1,
                )
                trace = extract_tool_trace(graph_messages[last_user_index + 1:])
            except Exception as e:
                answer, trace = f"⚠️ Error: {e}", []
        st.markdown(answer)
        show_trace(trace)

    st.session_state.messages.append({"role": "assistant", "content": answer, "trace": trace})
