import os
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

from retriever import get_context_and_score
from hitl import check_escalation_needed, get_human_response

load_dotenv()


# ── State Definition ────────────────────────────────────────
class GraphState(TypedDict):
    query: str
    context: str
    best_score: float
    sources: list
    intent: str
    llm_response: str
    escalated: bool
    human_response: str
    final_answer: str


# ── LLM Setup ───────────────────────────────────────────────
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.2,
    groq_api_key=os.getenv("GROQ_API_KEY")
)


# ── Prompt Template ─────────────────────────────────────────
RAG_PROMPT = PromptTemplate(
    input_variables=["context", "query"],
    template="""You are a helpful customer support assistant.
Use ONLY the context below to answer the customer's question.
If the answer is not in the context, say "I don't have enough information to answer that."

Context:
{context}

Customer Question: {query}

Answer:"""
)


# ── Node Functions ───────────────────────────────────────────

def input_node(state: GraphState) -> GraphState:
    print(f"\n[Node: Input] Processing query: '{state['query']}'")
    context, best_score, sources = get_context_and_score(state["query"])
    return {
        **state,
        "context": context,
        "best_score": best_score,
        "sources": sources
    }


def intent_classifier_node(state: GraphState) -> GraphState:
    print(f"[Node: Intent Classifier] Evaluating query...")
    needs_escalation = check_escalation_needed(
        query=state["query"],
        best_score=state["best_score"],
        context=state["context"]
    )
    intent = "escalate" if needs_escalation else "answerable"
    print(f"  → Intent: {intent}")
    return {**state, "intent": intent}


def rag_node(state: GraphState) -> GraphState:
    print("[Node: RAG] Generating answer from knowledge base...")
    prompt = RAG_PROMPT.format(
        context=state["context"],
        query=state["query"]
    )
    response = llm.invoke(prompt)
    answer = response.content
    return {
        **state,
        "llm_response": answer,
        "escalated": False,
        "final_answer": answer
    }


def hitl_node(state: GraphState) -> GraphState:
    print("[Node: HITL] Escalating to human agent...")
    human_answer = get_human_response(state["query"])
    return {
        **state,
        "escalated": True,
        "human_response": human_answer,
        "final_answer": human_answer
    }


def output_node(state: GraphState) -> GraphState:
    print("[Node: Output] Preparing final response...")
    return state


# ── Routing Function ─────────────────────────────────────────

def route_based_on_intent(state: GraphState) -> str:
    if state["intent"] == "escalate":
        return "hitl_node"
    return "rag_node"


# ── Build the Graph ──────────────────────────────────────────

def build_graph():
    graph = StateGraph(GraphState)

    graph.add_node("input_node", input_node)
    graph.add_node("intent_classifier_node", intent_classifier_node)
    graph.add_node("rag_node", rag_node)
    graph.add_node("hitl_node", hitl_node)
    graph.add_node("output_node", output_node)

    graph.set_entry_point("input_node")

    graph.add_edge("input_node", "intent_classifier_node")

    graph.add_conditional_edges(
        "intent_classifier_node",
        route_based_on_intent,
        {
            "rag_node": "rag_node",
            "hitl_node": "hitl_node"
        }
    )

    graph.add_edge("rag_node", "output_node")
    graph.add_edge("hitl_node", "output_node")
    graph.add_edge("output_node", END)

    return graph.compile()


rag_graph = build_graph()