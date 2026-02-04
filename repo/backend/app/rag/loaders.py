import os
from typing import List, Tuple


def list_text_files(root: str) -> List[str]:
    files = []
    for dirpath, _, filenames in os.walk(root):
        for f in filenames:
            if f.lower().endswith((".txt", ".md")):
                files.append(os.path.join(dirpath, f))
    return files


def load_text_file(path: str) -> Tuple[str, str]:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return os.path.basename(path), f.read()
