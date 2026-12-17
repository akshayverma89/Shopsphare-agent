import json
from langchain_core.tools import tool

import sql_tools
from retriever import get_retriever

# Retriever ek baar banao (embedding model load hone mein time lagta hai)
retriever = get_retriever()

@tool
def search_policy(query: str)->str:
    """
    Search the ShopSphere knowledge base for company policies and product info.
    Use this for questions about return, refund, cancellation, shipping, delivery,
    warranty, payment methods, coupons, membership, SuperCoins, FAQs, and product details.
    Do NOT use this for a specific customer's order or history.
    Input: a short search query in English, e.g. 'return window for fashion items'.
    """
    docs = retriever.invoke(query)
    if not docs:
        return "No relevant policy information found."
    parts = []

    for d in docs:
        parts.append(f"[Source: page{d.metadata.get('page')}]\n{d.page_content}")
    return "\n\n--\n\n".join(parts)

@tool
def lookup_order(order_id: str)->str:
    """Get details of one order from the database: item, category, amount, payment method,
    status, order date and delivery date.
    Use this when the user gives an order ID like 'SS-ORD-50012'.
    Input: the exact order ID.
    """

    order = sql_tools.get_order(order_id.strip().upper())
    if order is None:
        return f"No order Found with ID {order_id}."
    return json.dumps(order, ensure_ascii=False, default=str)


@tool
def lookup_customer_history(customer_id: str) -> str:
    """Get a customer's profile (Plus membership, SuperCoins), all their orders,
    and their past support tickets.
    Use this when the user gives a customer ID like 'CUST-1036', or when you need
    the customer's past complaints and order history.
    Input: the exact customer ID.
    """
    history = sql_tools.get_customer_history(customer_id.strip().upper())
    if history is None:
        return f"No customer found with ID {customer_id}."
    return json.dumps(history, ensure_ascii=False, default=str)



tools = [search_policy,lookup_order,lookup_customer_history]


if __name__ == "__main__":
    print(search_policy.invoke({"query": "return window for fashion items"})[:400])
    # print("\n", lookup_order.invoke({"order_id": "SS-ORD-50012"}))
    # print("\n", lookup_order.invoke({"order_id": "SS-ORD-99999"}))
    # print("\n", lookup_customer_history.invoke({"customer_id": "CUST-1036"})[:300])






