from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain.output_parsers import OutputFixingParser
from config import get_llm
from prompts.cross_check_prompt import CROSS_CHECK_PROMPT


def cross_check_claim(claim: str, evidence: list[dict]) -> dict:
    """
    Membandingkan satu klaim dengan kumpulan bukti yang ditemukan,
    menghasilkan skor keyakinan, verdict sementara, dan penjelasan
    dalam Bahasa Indonesia.
    """
    if not evidence:
        return {
            "score": 50,
            "verdict": "UNVERIFIED",
            "explanation": "Tidak ditemukan bukti yang relevan untuk memverifikasi klaim ini.",
        }

    # Ambil maksimal 5 bukti pertama agar prompt tidak terlalu panjang
    evidence_text = "\n\n".join(
        f"- Sumber: {item['url']}\n"
        f"  Judul: {item.get('title', '-')}\n"
        f"  Isi: {item['content'][:600]}"
        for item in evidence[:5]
    )

    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(CROSS_CHECK_PROMPT)
    parser = JsonOutputParser()
    fixing_parser = OutputFixingParser.from_llm(parser=parser, llm=llm)

    chain = prompt | llm | fixing_parser

    try:
        result = chain.invoke({"claim": claim, "evidence_text": evidence_text})
        # Validasi field yang wajib ada
        if "score" not in result or "verdict" not in result:
            raise ValueError("Field tidak lengkap")
        return result
    except Exception:
        return {
            "score": 50,
            "verdict": "UNVERIFIED",
            "explanation": "Terjadi kesalahan saat menilai klaim. Bukti tidak dapat diproses secara otomatis.",
        }