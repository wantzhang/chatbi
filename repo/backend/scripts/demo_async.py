import asyncio
from typing import List
from app.llm.provider import get_chat_model


async def main():
    llm = get_chat_model()
    qs = ["你好", "请解释GMV", "写一个SQL示例"]
    async def ask(q: str):
        r = await llm.ainvoke(q)
        print(q, "->", r.content)
    await asyncio.gather(*[ask(q) for q in qs])


if __name__ == "__main__":
    asyncio.run(main())
