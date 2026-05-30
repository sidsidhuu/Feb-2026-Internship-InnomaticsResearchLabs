def check_escalation_needed(query: str, best_score: float, context: str) -> bool:
    """
    Determine if a query should be escalated to a human agent.

    Escalation conditions:
    1. Low similarity score (chunks not relevant enough)
    2. No context retrieved
    3. Query contains sensitive/complex keywords
    """
    SCORE_THRESHOLD = 0.8   # ChromaDB cosine distance: lower = better
                             # above 0.8 means poor match

    ESCALATION_KEYWORDS = [
        "refund", "lawsuit", "legal", "complaint", "fraud",
        "urgent", "manager", "supervisor", "compensation",
        "broken", "damaged", "lost", "stolen", "cancel account"
    ]

    # Condition 1: no context found
    if not context.strip():
        print("  [HITL Trigger] No relevant context found in knowledge base.")
        return True

    # Condition 2: low confidence retrieval
    if best_score > SCORE_THRESHOLD:
        print(f"  [HITL Trigger] Low confidence score: {best_score:.4f}")
        return True

    # Condition 3: sensitive keywords in query
    query_lower = query.lower()
    for keyword in ESCALATION_KEYWORDS:
        if keyword in query_lower:
            print(f"  [HITL Trigger] Sensitive keyword detected: '{keyword}'")
            return True

    return False


def get_human_response(query: str) -> str:
    """
    Simulate human agent responding to an escalated query.
    In production, this would send to a ticketing system or live chat.
    """
    print("\n" + "=" * 50)
    print("🚨 ESCALATED TO HUMAN AGENT")
    print("=" * 50)
    print(f"Customer Query: {query}")
    print("-" * 50)

    # In a real system, this pauses and waits for a human to type
    human_input = input("Human Agent Response: ").strip()

    if not human_input:
        human_input = "Thank you for reaching out. A support agent will contact you within 24 hours."

    return human_input