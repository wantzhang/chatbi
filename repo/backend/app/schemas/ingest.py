from typing import Optional
from pydantic import BaseModel


class IngestDirRequest(BaseModel):
    path: str
    rebuild: bool = False
    chunk_size: int = 1000
    chunk_overlap: int = 200


class IngestUploadResponse(BaseModel):
    filename: str
    stored_path: str
    ok: bool
    error: Optional[str] = None
