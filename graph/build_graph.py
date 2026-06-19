from langgraph.graph import StateGraph, END
from graph.state import FactCheckState
from graph.nodes import (
    extract_claims_node,
    search_evidence_node,
    cross_check_node,
    prepare_retry_node,
    aggregate_node,
    generate_verdict_node,
)
from graph.edges import route_after_cross_check


def build_graph():
    """
    Menyusun seluruh alur LangGraph untuk sistem Fake News Detector.

    Alur:
        extract_claims -> search_evidence -> cross_check
            -> (conditional) -> prepare_retry -> search_evidence (loop)
            -> (conditional) -> aggregate -> generate_verdict -> END
    """
    workflow = StateGraph(FactCheckState)

    # Daftarkan semua node
    workflow.add_node("extract_claims", extract_claims_node)
    workflow.add_node("search_evidence", search_evidence_node)
    workflow.add_node("cross_check", cross_check_node)
    workflow.add_node("prepare_retry", prepare_retry_node)
    workflow.add_node("aggregate", aggregate_node)
    workflow.add_node("generate_verdict", generate_verdict_node)

    # Titik mulai
    workflow.set_entry_point("extract_claims")

    # Edge linear
    workflow.add_edge("extract_claims", "search_evidence")
    workflow.add_edge("search_evidence", "cross_check")

    # Conditional edge: bisa loop balik ke search_evidence via prepare_retry
    workflow.add_conditional_edges(
        "cross_check",
        route_after_cross_check,
        {
            "prepare_retry": "prepare_retry",
            "aggregate": "aggregate",
        },
    )

    workflow.add_edge("prepare_retry", "search_evidence")
    workflow.add_edge("aggregate", "generate_verdict")
    workflow.add_edge("generate_verdict", END)

    return workflow.compile()