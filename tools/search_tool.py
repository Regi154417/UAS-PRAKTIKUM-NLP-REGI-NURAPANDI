from langchain_community.tools.tavily_search import TavilySearchResults
from config import TAVILY_API_KEY, TRUSTED_DOMAINS, SEARCH_KEYWORDS_ID


def _build_search_tool(
    include_domains: list[str] | None = None,
    max_results: int = 5,
) -> TavilySearchResults:
    """Membuat instance TavilySearchResults dengan konfigurasi yang diberikan."""
    kwargs = {
        "api_key": TAVILY_API_KEY,
        "max_results": max_results,
    }
    if include_domains:
        kwargs["include_domains"] = include_domains
    return TavilySearchResults(**kwargs)


def search_trusted_first(query: str, max_results: int = 5) -> list[dict]:
    """
    Strategi pencarian dua tahap khusus konten Indonesia:

    Tahap 1 — Cari di domain cek fakta Indonesia yang terdaftar
               di TRUSTED_DOMAINS. Query disertai kata kunci
               Bahasa Indonesia agar lebih relevan.
    Tahap 2 — Jika Tahap 1 tidak menghasilkan apa-apa, lakukan
               pencarian umum dengan menambahkan kata kunci
               "cek fakta hoaks klarifikasi" pada query.
    """
    # Tahap 1: prioritas sumber terpercaya lokal
    # Tambahkan kata kunci Bahasa Indonesia agar hasil lebih relevan
    query_id = f"{query} {SEARCH_KEYWORDS_ID}".strip()

    trusted_tool = _build_search_tool(
        include_domains=TRUSTED_DOMAINS,
        max_results=max_results,
    )

    try:
        results = trusted_tool.invoke({"query": query_id})
    except Exception:
        results = []

    # Tahap 2: fallback ke pencarian umum jika tidak ada hasil dari sumber terpercaya
    if not results:
        general_tool = _build_search_tool(max_results=max_results)
        fallback_query = f"{query} cek fakta hoaks klarifikasi Indonesia"
        try:
            results = general_tool.invoke({"query": fallback_query})
        except Exception:
            results = []

    evidence = []
    for item in results:
        url = item.get("url", "")
        evidence.append({
            "title": item.get("title", "Tanpa judul"),
            "url": url,
            "content": item.get("content", ""),
            "source": (
                "trusted"
                if any(domain in url for domain in TRUSTED_DOMAINS)
                else "general"
            ),
        })

    return evidence