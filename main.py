from agent import build_agent, extract_text

MAX_HISTORY = 20      # itne messages hi yaad rakhna (zyada hoga to token aur quota badhega)


def main():
    agent = build_agent()
    history = []

    print("ShopSphere Support Copilot ('exit' likho band karne ke liye)")

    while True:
        question = input("\nYou: ").strip()
        if not question:
            continue
        if question.lower() in ("exit", "quit", "q"):
            print("Bye!")
            break

        history.append({"role": "user", "content": question})

        try:
            result = agent.invoke({"messages": history[-MAX_HISTORY:]})
        except Exception as e:
            print(f"\n[Error] {e}")
            history.pop()          # fail hua sawal history se hata do
            continue

        answer = extract_text(result["messages"][-1])
        history.append({"role": "assistant", "content": answer})
        print(f"\nCopilot: {answer}")


if __name__ == "__main__":
    main()