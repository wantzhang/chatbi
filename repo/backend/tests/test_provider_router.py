from app.llm.provider import ChatRouter, MockLLM

def test_router_fallback():
    router = ChatRouter(providers=[], name="test-model")
    out = router.invoke("hello").content
    assert "[MOCK:" in out
