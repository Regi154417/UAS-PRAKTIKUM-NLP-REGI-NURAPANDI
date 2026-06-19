from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain.output_parsers import OutputFixingParser
from config import get_llm
from prompts.verdict_prompt import VERDICT_PROMPT


def generate_final_verdict(claim_scores: dict) -> dict:
    """
    Menggabungkan hasil cross-check semua klaim menjadi
    satu verdict akhir untuk keseluruhan artikel.
    """
    claims_summary = "\n".join(
        f'- Klaim: "{claim}"\n'
        f'  Verdict: {data["verdict"]} (skor {data["score"]}/100)\n'
        f'  Penjelasan: {data["explanation"]}'
        for claim, data in claim_scores.items()
    )

    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(VERDICT_PROMPT)
    parser = JsonOutputParser()
    fixing_parser = OutputFixingParser.from_llm(parser=parser, llm=llm)

    chain = prompt | llm | fixing_parser

    try:
        result = chain.invoke({"claims_summary": claims_summary})
        if "overall_verdict" not in result:
            raise ValueError("Field overall_verdict tidak ditemukan")
    except Exception:
        # Fallback: tentukan verdict berdasarkan mayoritas skor
        verdicts = [data["verdict"] for data in claim_scores.values()]
        if "FALSE" in verdicts:
            overall = "FALSE"
        elif "MISLEADING" in verdicts:
            overall = "MISLEADING"
        elif all(v == "TRUE" for v in verdicts):
            overall = "TRUE"
        else:
            overall = "UNVERIFIED"

        result = {
            "overall_verdict": overall,
            "summary": "Sistem tidak dapat menghasilkan ringkasan otomatis. "
                       "Silakan periksa detail per klaim di bawah ini.",
        }

    # Selalu sertakan claim_scores di verdict akhir
    result["claim_scores"] = claim_scores
    return result