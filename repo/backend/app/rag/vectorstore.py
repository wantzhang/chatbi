import os
from typing import List, Tuple
from langchain.docstore.document import Document
from langchain_community.vectorstores import FAISS
from .splitter import get_splitter


def build_index_from_texts(
    docs: List[Tuple[str, str]], embedder, index_dir: str, chunk_size: int, chunk_overlap: int
) -> FAISS:
    os.makedirs(index_dir, exist_ok=True)
    splitter = get_splitter(chunk_size, chunk_overlap)
    chunks = []
    metas = []
    for source, content in docs:
        for i, chunk in enumerate(splitter.split_text(content)):
            chunks.append(chunk)
            metas.append({"source": source, "chunk_id": i})
    vs = FAISS.from_texts(chunks, embedder, metadatas=metas)
    vs.save_local(index_dir)
    return vs


def load_index(index_dir: str, embedder) -> FAISS:
    return FAISS.load_local(index_dir, embedder, allow_dangerous_deserialization=True)
