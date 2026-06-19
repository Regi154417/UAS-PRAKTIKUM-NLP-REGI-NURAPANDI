from typing import TypedDict, List, Dict, Any


class ClaimEvidence(TypedDict):
    """Satu potongan bukti yang ditemukan dari hasil pencarian."""
    title: str
    url: str
    content: str
    source: str  # "trusted" atau "general"


class ClaimScore(TypedDict):
    """Hasil penilaian satu klaim setelah cross-check."""
    score: int        # 0-100
    verdict: str      # TRUE | FALSE | MISLEADING | UNVERIFIED
    explanation: str


class FactCheckState(TypedDict):
    """
    State global yang dibawa antar node di LangGraph.
    Setiap node hanya memodifikasi bagian yang relevan dengan tugasnya.
    """
    article_text: str
    claims: List[str]
    evidence: Dict[str, List[ClaimEvidence]]
    claim_scores: Dict[str, ClaimScore]
    retry_count: Dict[str, int]
    final_verdict: Dict[str, Any]