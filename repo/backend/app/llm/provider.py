import hashlib
from typing import Any, List
import numpy as np
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.schema import BaseMessage, AIMessage
from ..core.config import get_settings
import logging


class MockLLM:
    def __init__(self, model_name: str = "mock-llm") -> None:
        self.model_name = model_name

    def invoke(self, input: Any) -> AIMessage:
        text = str(input)
        return AIMessage(content=f"[MOCK:{self.model_name}] {text}")

    async def ainvoke(self, input: Any) -> AIMessage:
        return self.invoke(input)

    def stream(self, input: Any) -> Any:
        text = str(input)
        full_text = f"[MOCK:{self.model_name}] {text}"
        # Simulate streaming by yielding chunks
        chunk_size = 5
        for i in range(0, len(full_text), chunk_size):
            yield AIMessage(content=full_text[i:i+chunk_size])


class ChatRouter:
    def __init__(self, providers: List[Any], name: str) -> None:
        self.providers = providers
        self.name = name
        self.logger = logging.getLogger("llm.router")

    def _try(self, fn_name: str, *args, **kwargs) -> AIMessage | Any:
        last_exc = None
        s = get_settings()
        retries = max(0, s.MAX_RETRIES)
        for idx, prov in enumerate(self.providers):
            for attempt in range(retries + 1):
                try:
                    fn = getattr(prov, fn_name)
                    return fn(*args, **kwargs)
                except Exception as e:
                    last_exc = e
                    self.logger.warning(f"provider_failed name={self.name} idx={idx} attempt={attempt} err={type(e).__name__}: {e}")
            # next provider
        self.logger.error(f"all_providers_failed name={self.name} err={type(last_exc).__name__ if last_exc else 'unknown'}")
        fallback = MockLLM(model_name=f"{self.name}-fallback")
        fn = getattr(fallback, fn_name)
        return fn(*args, **kwargs)

    def invoke(self, input: Any) -> AIMessage:
        return self._try("invoke", input)

    async def ainvoke(self, input: Any) -> AIMessage:
        for idx, prov in enumerate(self.providers):
            try:
                if hasattr(prov, "ainvoke"):
                    return await prov.ainvoke(input)
                return prov.invoke(input)
            except Exception as e:
                self.logger.warning(f"provider_failed_async name={self.name} idx={idx} err={type(e).__name__}: {e}")
        return await MockLLM(model_name=f"{self.name}-fallback").ainvoke(input)

    def stream(self, input: Any) -> Any:
        for idx, prov in enumerate(self.providers):
            try:
                if hasattr(prov, "stream"):
                    return prov.stream(input)
                msg = prov.invoke(input)
                text = getattr(msg, "content", str(msg))
                chunk = 20
                for i in range(0, len(text), chunk):
                    yield AIMessage(content=text[i:i+chunk])
                return
            except Exception as e:
                self.logger.warning(f"provider_failed_stream name={self.name} idx={idx} err={type(e).__name__}: {e}")
        fallback = MockLLM(model_name=f"{self.name}-fallback")
        return fallback.stream(input)


class MockEmbeddings:
    def __init__(self, dim: int = 768) -> None:
        self.dim = dim

    def embed_query(self, text: str) -> List[float]:
        h = hashlib.sha256(text.encode("utf-8")).digest()
        seed = int.from_bytes(h[:8], "big")
        rng = np.random.default_rng(seed)
        vec = rng.standard_normal(self.dim)
        return vec.tolist()

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self.embed_query(t) for t in texts]


def get_chat_model():
    s = get_settings()
    order_tokens = [t.strip() for t in s.PROVIDER_ORDER.split(",") if t.strip()]
    providers: List[Any] = []
    for tok in order_tokens:
        if tok == "deepseek" and s.DEEPSEEK_API_KEY and s.DEEPSEEK_BASE_URL:
            providers.append(
                ChatOpenAI(
                    model=s.MODEL_NAME,
                    api_key=s.DEEPSEEK_API_KEY,
                    base_url=s.DEEPSEEK_BASE_URL,
                    streaming=True,
                )
            )
        elif tok == "openai" and s.OPENAI_API_KEY and s.OPENAI_BASE_URL:
            providers.append(
                ChatOpenAI(
                    model=s.MODEL_NAME,
                    api_key=s.OPENAI_API_KEY,
                    base_url=s.OPENAI_BASE_URL,
                    streaming=True,
                )
            )
        elif tok == "mock":
            providers.append(MockLLM(model_name="mock-deepseek"))
    if not providers:
        providers = [MockLLM(model_name="mock-deepseek")]
    return ChatRouter(providers=providers, name=s.MODEL_NAME)


def get_embeddings():
    s = get_settings()
    if s.EMBEDDING_MODE == "openai":
        if s.DEEPSEEK_API_KEY and s.DEEPSEEK_BASE_URL:
            return OpenAIEmbeddings(api_key=s.DEEPSEEK_API_KEY, base_url=s.DEEPSEEK_BASE_URL)
        if s.OPENAI_API_KEY and s.OPENAI_BASE_URL:
            return OpenAIEmbeddings(api_key=s.OPENAI_API_KEY, base_url=s.OPENAI_BASE_URL)
    return MockEmbeddings()
