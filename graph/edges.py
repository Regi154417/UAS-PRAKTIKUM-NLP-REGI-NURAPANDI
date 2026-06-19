from config import MAX_RETRY
from graph.state import FactCheckState


def route_after_cross_check(state: FactCheckState) -> str:
    """
    Conditional edge setelah node cross_check.

    Jika ada klaim dengan skor 50-79 (artinya bukti belum cukup kuat
    untuk menyimpulkan TRUE/FALSE/MISLEADING) dan retry-nya belum
    mencapai batas, maka alur diarahkan ke 'prepare_retry' untuk
    melakukan pencarian ulang dengan query yang lebih spesifik.

    Jika semua klaim sudah memiliki bukti yang cukup atau retry
    sudah maksimal, alur lanjut ke 'aggregate'.
    """
    for claim, score_data in state["claim_scores"].items():
        is_inconclusive = 50 <= score_data["score"] <= 79
        retry_available = state["retry_count"].get(claim, 0) < MAX_RETRY

        if is_inconclusive and retry_available:
            return "prepare_retry"

    return "aggregate"