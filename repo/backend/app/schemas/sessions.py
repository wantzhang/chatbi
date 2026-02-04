from typing import List
from pydantic import BaseModel


class Session(BaseModel):
    id: str
    name: str


class SessionList(BaseModel):
    sessions: List[Session]
