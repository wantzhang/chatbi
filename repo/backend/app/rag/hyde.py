from typing import Optional


def hyde_generate(llm, question: str, system_prompt: Optional[str] = None) -> str:
    text = question if not system_prompt else f"{system_prompt}\n{question}"
    resp = llm.invoke(text)
    return str(resp.content)
