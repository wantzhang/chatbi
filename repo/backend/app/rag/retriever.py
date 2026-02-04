from typing import Any, List
from langchain.schema import Document


def get_retriever(vs: Any, top_k: int):
    base = vs.as_retriever(search_kwargs={"k": top_k})
    return RerankRetriever(base)


class RerankRetriever:
    def __init__(self, base):
        self.base = base

    def get_relevant_documents(self, query: str) -> List[Document]:
        docs = self.base.get_relevant_documents(query)
        tokens = set(query.lower().split())
        def score(d: Document) -> int:
            text = d.page_content.lower()
            return sum(1 for t in tokens if t and t in text)
        return sorted(docs, key=score, reverse=True)
