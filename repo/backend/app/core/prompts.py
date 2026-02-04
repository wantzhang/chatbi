from typing import Optional

_registry = {
    "default": "You are a helpful BI assistant.",
    "concise:v1": "Answer briefly with key points only.",
}

def get_prompt(name: Optional[str]) -> Optional[str]:
    if not name:
        return None
    return _registry.get(name)
