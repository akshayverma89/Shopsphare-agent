from datetime import date
from langchain.agents import create_agent

from llm import get_llm
from tools import tools

SYSTEM_PROMPT = f"""You are ShopSphere's customer support copilot, helping a support employee
answer customer questions. Today's date is {date.today().isoformat()}.

TOOLS
- search_policy: for policies, rules, FAQs, shipping, returns, refunds, warranty, payments, product info.
- lookup_order: when an order ID (like SS-ORD-50012) is mentioned.
- lookup_customer_history: when a customer ID (like CUST-1036) is mentioned, or you need past tickets/orders.

RULES
1. For any policy question, ALWAYS call search_policy first. Never answer policy from your own memory.
2. For questions about a specific order or customer (eligible for return? refund status?), use the database tool
   AND search_policy, then combine both. Check the item's category and delivery date against the policy window.
3. If the customer is a Plus member (is_plus = 1), mention Plus benefits when relevant.
4. If a tool returns nothing, say clearly that the information was not found. Never guess or make up data.
5. When using policy information, mention the source page.
6. Reply in the same language the user writes in (Hindi, English or Hinglish). Keep answers short and clear.
"""

def build_agent():
    return create_agent(
        model=get_llm(),
        tools=tools,
        system_prompt= SYSTEM_PROMPT
    )

def extract_text(message)->str:
     # Gemini kabhi content ko parts ki list mein bhejta hai
     content = message.content
     if isinstance(content,list):
          return "".join(
               part.get("text","") if isinstance(part, dict) else str(part)
               for part in content
          )
     return content

def ask(agent,question: str)->str:
     result = agent.invoke({"messages": [{"role":"user","content":question}]})
     return extract_text(result["messages"][-1])



if __name__ == "__main__":
    agent = build_agent()
    for q in [
        "Fashion items ka return window kitna hai?",
        "Order SS-ORD-50012 ka status kya hai?",
        "Order SS-ORD-50033 return ho sakta hai kya?",
    ]:
        print("\nQ:", q)
        print("A:", ask(agent, q))

