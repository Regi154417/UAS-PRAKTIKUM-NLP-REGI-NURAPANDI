import json
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain.output_parsers import OutputFixingParser
from config import get_llm
from prompts.claim_extraction_prompt import CLAIM_EXTRACTION_PROMPT


def extract_claims(article_text: str) -> list[str]:
    """
    Menggunakan LangChain (PromptTemplate + LLM + JsonOutputParser)
    untuk memecah teks artikel menjadi daftar klaim faktual.
    Jika output LLM tidak valid JSON, OutputFixingParser akan
    mencoba memperbaikinya secara otomatis.
    """
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(CLAIM_EXTRACTION_PROMPT)
    parser = JsonOutputParser()
    fixing_parser = OutputFixingParser.from_llm(parser=parser, llm=llm)

    chain = prompt | llm | fixing_parser

    try:
        result = chain.invoke({"article_text": article_text})
        claims = result.get("claims", [])
        # Pastikan hasilnya adalah list dan tidak kosong
        if not isinstance(claims, list) or len(claims) == 0:
            return [article_text[:300]]
        return claims
    except Exception:
        # Fallback: perlakukan seluruh teks sebagai satu klaim
        return [article_text[:300]]