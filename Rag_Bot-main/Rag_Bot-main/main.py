from graph import rag_graph

def display_response(result: dict):
    """Pretty-print the final result."""
    print("\n" + "=" * 50)
    print("RESPONSE")
    print("=" * 50)
    print(f"Answer: {result['final_answer']}")

    if result.get("escalated"):
        print("\n⚠️  This query was handled by a human agent.")
    else:
        print(f"\n📊 Confidence Score: {result['best_score']:.4f} (lower = better match)")
        if result.get("sources"):
            print("📄 Sources used:")
            for s in result["sources"][:2]:  # show top 2 sources
                print(f"   - Page {s['page']} | Score: {s['score']}")

    print("=" * 50)


def main():
    print("\n" + "🤖 " * 10)
    print("  RAG-Based Customer Support Assistant")
    print("  Powered by LangGraph + ChromaDB + OpenAI")
    print("🤖 " * 10)
    print("\nType your question below. Type 'exit' to quit.\n")

    while True:
        user_query = input("You: ").strip()

        if not user_query:
            print("Please enter a question.\n")
            continue

        if user_query.lower() in ["exit", "quit", "bye"]:
            print("Goodbye! 👋")
            break

        try:
            # Run the LangGraph workflow
            initial_state = {
                "query": user_query,
                "context": "",
                "best_score": 1.0,
                "sources": [],
                "intent": "",
                "llm_response": "",
                "escalated": False,
                "human_response": "",
                "final_answer": ""
            }

            result = rag_graph.invoke(initial_state)
            display_response(result)

        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please check your API key and ChromaDB setup.\n")


if __name__ == "__main__":
    main()