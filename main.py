from uuid import uuid4

from agent import build_agent, extract_text


def main():
    agent = build_agent()
    config = {"configurable": {"thread_id": str(uuid4())}}

    print("ShopSphere Support Copilot ('exit' likho band karne ke liye)")

    while True:
        question = input("\nYou: ").strip()
        if not question:
            continue
        if question.lower() in ("exit", "quit", "q"):
            print("Bye!")
            break

        try:
            result = agent.invoke(
                {"messages": [{"role": "user", "content": question}]},
                config=config,
            )
        except Exception as e:
            print(f"\n[Error] {e}")
            continue

        answer = extract_text(result["messages"][-1])
        print(f"\nCopilot: {answer}")


if __name__ == "__main__":
    main()
