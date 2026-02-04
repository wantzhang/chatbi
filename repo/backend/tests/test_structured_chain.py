from app.rag.chains import build_structured_chain
from app.llm.provider import MockLLM

def test_structured_repair():
    llm = MockLLM()
    chain = build_structured_chain(llm)
    obj = chain("返回一个BI意图")
    assert obj is not None
