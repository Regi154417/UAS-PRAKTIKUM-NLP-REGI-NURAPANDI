from tools.search_tool import search_trusted_first


def search_evidence_for_claim(claim: str, extra_context: str = "") -> list[dict]:
    """
    Membungkus pemanggilan tool pencarian (Tavily) untuk satu klaim.
    Query selalu dibuat dalam Bahasa Indonesia.
    extra_context digunakan saat retry agar query lebih spesifik.
    """
    # Query dibuat dalam Bahasa Indonesia, gabungkan klaim + konteks tambahan
    query = f"{claim} {extra_context}".strip()
    return search_trusted_first(query)