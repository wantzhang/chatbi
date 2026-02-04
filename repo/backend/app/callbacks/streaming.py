from typing import AsyncIterator
from langchain.schema import AIMessage


async def sse_chunks_from_text(text: str) -> AsyncIterator[str]:
    for i in range(0, len(text), 50):
        yield text[i : i + 50]
    yield ""
