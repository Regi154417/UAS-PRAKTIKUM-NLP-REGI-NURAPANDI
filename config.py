import os
from dotenv import load_dotenv

load_dotenv()

# ===== LLM Configuration =====
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# ===== Tavily Configuration =====
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# ===== LangSmith Configuration =====
os.environ["LANGCHAIN_TRACING_V2"] = os.getenv("LANGCHAIN_TRACING_V2", "false")
os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT", "fake-news-detector-id")

# ===== Domain Sumber Terpercaya (Indonesia) =====
TRUSTED_DOMAINS = [
    "turnbackhoax.id",        # Database hoax Mafindo
    "cekfakta.tempo.co",      # Tempo Cek Fakta
    "www.kompas.com",         # Kompas Cek Fakta
    "www.liputan6.com",       # Liputan6 Cek Fakta
    "tirto.id",               # Tirto
    "factcheck.afp.com",      # AFP Fact Check Indonesia
    "cekfakta.com",           # Mafindo Cek Fakta
    "health.detik.com",       # Detik Health (untuk klaim kesehatan)
    "www.antaranews.com",     # Antara News (kantor berita resmi negara)
]

# ===== Kata Kunci Tambahan untuk Pencarian Cek Fakta =====
SEARCH_KEYWORDS_ID = "cek fakta hoaks klarifikasi"

# ===== Batas Retry untuk LangGraph =====
MAX_RETRY = 1


def get_llm(temperature: float = 0.0):
    """Mengembalikan instance LLM berdasarkan provider yang dipilih di .env."""
    if LLM_PROVIDER == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=LLM_MODEL,
            api_key=GROQ_API_KEY,
            temperature=temperature,
        )
    else:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=LLM_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=temperature,
        )