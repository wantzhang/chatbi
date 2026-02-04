import os
import sqlite3
from typing import List, Dict
from ..core.config import get_settings

def _conn():
    s = get_settings()
    os.makedirs(os.path.dirname(s.SESSIONS_DB_PATH), exist_ok=True)
    return sqlite3.connect(s.SESSIONS_DB_PATH)

def init_db():
    with _conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, name TEXT)")
        c.commit()

def list_sessions() -> List[Dict[str, str]]:
    with _conn() as c:
        cur = c.execute("SELECT id, name FROM sessions ORDER BY id")
        rows = cur.fetchall()
        return [{"id": r[0], "name": r[1]} for r in rows]

def create_session() -> Dict[str, str]:
    with _conn() as c:
        cur = c.execute("SELECT COUNT(*) FROM sessions")
        n = cur.fetchone()[0] + 1
        sid = str(n)
        name = f"Session {sid}"
        c.execute("INSERT OR REPLACE INTO sessions (id, name) VALUES (?, ?)", (sid, name))
        c.commit()
        return {"id": sid, "name": name}

def delete_session(sid: str):
    with _conn() as c:
        c.execute("DELETE FROM sessions WHERE id = ?", (sid,))
        c.commit()
