from typing import Dict, List
from langchain.memory import ConversationBufferMemory


_memories: Dict[str, ConversationBufferMemory] = {}


def get_memory(session_id: str) -> ConversationBufferMemory:
    if session_id not in _memories:
        _memories[session_id] = ConversationBufferMemory(return_messages=True)
    return _memories[session_id]


def clear_memory(session_id: str) -> None:
    if session_id in _memories:
        _memories[session_id].clear()
