from config import MAX_RETRY
from graph.state import FactCheckState
from chains.claim_extraction import extract_claims
from chains.evidence_search import search_evidence_for_claim
from chains.cross_check import cross_check_claim
from chains.verdict_generator import generate_final_verdict


def extract_claims_node(state: FactCheckState) -> FactCheckState:
    """
    Node pertama: memecah teks artikel/klaim menjadi beberapa
    klaim faktual yang bisa diverifikasi (menggunakan LangChain).
    """
    claims = extract_claims(state["article_text"])

    return {
        **state,
        "claims": claims,
        "evidence": {},
        "claim_scores": {},
        "retry_count": {claim: 0 for claim in claims},
    }


def search_evidence_node(state: FactCheckState) -> FactCheckState:
    """
    Mencari bukti pembanding untuk setiap klaim yang belum
    memiliki bukti (atau yang dikosongkan ulang oleh prepare_retry_node).
    Seluruh query dibuat dalam Bahasa Indonesia agar hasil pencarian
    lebih relevan untuk konten lokal.
    """
    evidence = dict(state.get("evidence", {}))

    for claim in state["claims"]:
        if claim not in evidence or not evidence[claim]:
            extra_context = ""
            if state["retry_count"].get(claim, 0) > 0:
                # Pada percobaan ulang, perluas query agar lebih spesifik
                # dan arahkan ke sumber cek fakta resmi
                extra_context = "berita terbaru fakta resmi klarifikasi cek fakta hoaks"

            evidence[claim] = search_evidence_for_claim(claim, extra_context)

    return {**state, "evidence": evidence}


def cross_check_node(state: FactCheckState) -> FactCheckState:
    """
    Membandingkan setiap klaim dengan bukti yang ditemukan,
    menghasilkan skor keyakinan dan verdict sementara per klaim.
    """
    scores = dict(state.get("claim_scores", {}))

    for claim in state["claims"]:
        scores[claim] = cross_check_claim(claim, state["evidence"].get(claim, []))

    return {**state, "claim_scores": scores}


def prepare_retry_node(state: FactCheckState) -> FactCheckState:
    """
    Dijalankan hanya jika ada klaim dengan bukti tidak cukup (skor 50-79)
    dan jumlah retry belum mencapai MAX_RETRY.
    Mengosongkan evidence klaim tersebut agar search_evidence_node
    mencari ulang dengan query yang lebih spesifik.
    """
    evidence = dict(state["evidence"])
    retry_count = dict(state["retry_count"])

    for claim, score_data in state["claim_scores"].items():
        if 50 <= score_data["score"] <= 79 and retry_count.get(claim, 0) < MAX_RETRY:
            retry_count[claim] += 1
            evidence[claim] = []

    return {**state, "evidence": evidence, "retry_count": retry_count}


def aggregate_node(state: FactCheckState) -> FactCheckState:
    """
    Checkpoint sebelum menghasilkan verdict akhir.
    Tidak mengubah state, hanya digunakan sebagai titik agregasi
    yang terlihat jelas di trace LangSmith.
    """
    return state


def generate_verdict_node(state: FactCheckState) -> FactCheckState:
    """
    Node terakhir: menggabungkan seluruh hasil per klaim menjadi
    satu verdict akhir untuk artikel secara keseluruhan.
    """
    final_verdict = generate_final_verdict(state["claim_scores"])
    return {**state, "final_verdict": final_verdict}