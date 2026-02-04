import os
import json
import time
from typing import List
from fastapi import FastAPI, UploadFile, File, HTTPException, Request, Depends
from fastapi import Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from .core.logging import setup_logging
from .core.config import get_settings
from .llm.provider import get_chat_model, get_embeddings
from .rag.loaders import list_text_files, load_text_file
from .rag.vectorstore import build_index_from_texts, load_index
from .rag.retriever import get_retriever
from .rag.chains import build_rag_chain
from .rag.chains import build_structured_chain
from .memory.session_memory import get_memory, clear_memory
from .schemas.chat import ChatRequest, ChatResponse, Citation, Trace
from .schemas.ingest import IngestDirRequest, IngestUploadResponse
from .agent.react_agent import get_agent
from .core.prompts import get_prompt
from .storage.sessions_store import init_db, list_sessions, create_session, delete_session


setup_logging()
app = FastAPI(title="Local ChatBI")
_metrics = {"requests": 0, "errors": 0, "latency_sum_ms": 0.0, "by_route": {}}
init_db()

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.time()
    route_key = f"{request.method} {request.url.path}"
    try:
        response = await call_next(request)
        ok = True
        return response
    except Exception as e:
        ok = False
        raise
    finally:
        dur = (time.time() - start) * 1000.0
        _metrics["requests"] += 1
        _metrics["latency_sum_ms"] += dur
        if not ok:
            _metrics["errors"] += 1
        r = _metrics["by_route"].setdefault(route_key, {"count": 0, "errors": 0, "latency_sum_ms": 0.0})
        r["count"] += 1
        r["latency_sum_ms"] += dur
        if not ok:
            r["errors"] += 1

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/ui", StaticFiles(directory="public", html=True), name="ui")

@app.get("/")
def root():
    return {"message": "Local ChatBI backend", "openapi": "/docs", "health": "/api/health", "ui": "/ui"}


@app.get("/api/health")
def health():
    s = get_settings()
    return {
        "status": "ok",
        "model": s.MODEL_NAME,
        "has_key": bool(s.DEEPSEEK_API_KEY),
        "index_dir": s.INDEX_DIR,
        "allowed_root": s.ALLOWED_INGEST_ROOT,
    }

@app.get("/api/metrics")
def metrics():
    total = _metrics["requests"]
    avg = (_metrics["latency_sum_ms"] / total) if total else 0.0
    return {"total": total, "errors": _metrics["errors"], "avg_latency_ms": avg, "routes": _metrics["by_route"]}

_rate_state = {}

def require_key(req: Request):
    s = get_settings()
    provided = req.headers.get("X-API-Key") or req.headers.get("Authorization", "").replace("Bearer ", "")
    valid_keys = [k.strip() for k in s.API_KEYS.split(",") if k.strip()]
    if not provided and s.ALLOW_ANON:
        key = "anon"
    elif provided and (provided in valid_keys):
        key = provided
    else:
        raise HTTPException(status_code=401, detail="unauthorized")
    now = time.time()
    window = s.RATE_LIMIT_WINDOW_SEC
    limit = s.RATE_LIMIT_MAX_REQUESTS
    bucket = _rate_state.setdefault(key, [])
    bucket = [t for t in bucket if now - t <= window]
    if len(bucket) >= limit:
        raise HTTPException(status_code=429, detail="rate limit exceeded")
    bucket.append(now)
    _rate_state[key] = bucket
    return None

def check_blocked_terms(text: str) -> None:
    s = get_settings()
    blocked = [t.strip().lower() for t in s.BLOCKED_TERMS.split(",") if t.strip()]
    lower = (text or "").lower()
    for t in blocked:
        if t and t in lower:
            raise HTTPException(status_code=400, detail="content blocked")


def ensure_allowed_path(path: str) -> None:
    s = get_settings()
    root = os.path.abspath(s.ALLOWED_INGEST_ROOT)
    target = os.path.abspath(path)
    if not target.startswith(root):
        raise HTTPException(status_code=400, detail="path not allowed")


def ensure_index(embedder):
    s = get_settings()
    try:
        return load_index(s.INDEX_DIR, embedder)
    except Exception:
        files = list_text_files(s.ALLOWED_INGEST_ROOT)
        docs = [load_text_file(p) for p in files]
        return build_index_from_texts(docs, embedder, s.INDEX_DIR, 1000, 200)


@app.post("/api/ingest/upload")
async def ingest_upload(file: UploadFile = File(...), _auth: None = Depends(require_key)) -> IngestUploadResponse:
    s = get_settings()
    os.makedirs(s.ALLOWED_INGEST_ROOT, exist_ok=True)
    name = file.filename
    path = os.path.join(s.ALLOWED_INGEST_ROOT, name)
    data = await file.read()
    with open(path, "wb") as f:
        f.write(data)
    return IngestUploadResponse(filename=name, stored_path=path, ok=True)


@app.post("/api/ingest/dir")
def ingest_dir(req: IngestDirRequest, _auth: None = Depends(require_key)):
    ensure_allowed_path(req.path)
    s = get_settings()
    embedder = get_embeddings()
    files = list_text_files(req.path)
    docs = [load_text_file(p) for p in files]
    build_index_from_texts(docs, embedder, s.INDEX_DIR, req.chunk_size, req.chunk_overlap)
    return {"ok": True, "files": len(files)}


@app.get("/api/index/status")
def index_status(_auth: None = Depends(require_key)):
    s = get_settings()
    if not os.path.isdir(s.INDEX_DIR):
        return {"built": False}
    return {"built": True, "dir": s.INDEX_DIR}


@app.post("/api/index/rebuild")
def index_rebuild(_auth: None = Depends(require_key)):
    s = get_settings()
    embedder = get_embeddings()
    files = list_text_files(s.ALLOWED_INGEST_ROOT)
    docs = [load_text_file(p) for p in files]
    build_index_from_texts(docs, embedder, s.INDEX_DIR, 1000, 200)
    return {"ok": True}


@app.post("/api/chat")
def chat(req: ChatRequest, _auth: None = Depends(require_key)) -> ChatResponse:
    llm = get_chat_model()
    s = get_settings()
    check_blocked_terms(req.message)
    mem = get_memory(req.session_id)
    resp_text = ""
    citations: List[Citation] = None
    used_rag = req.mode == "rag" or req.params.rag_enabled
    used_tools = False
    structured_obj = None
    system_prompt = req.params.system_prompt or get_prompt(s.PROMPT_NAME)

    if req.mode == "structured" or req.params.structured_enabled:
        chain = build_structured_chain(llm, system_prompt)
        obj = chain(req.message)
        structured_obj = obj.model_dump()
        resp_text = "structured"
    elif req.mode == "agent" or req.params.tools_enabled:
        embedder = get_embeddings()
        vs = ensure_index(embedder)
        retriever = get_retriever(vs, req.params.top_k)
        agent = get_agent(retriever)
        resp_text = agent.invoke({"input": req.message})["output"]
        used_tools = True
    elif used_rag:
        embedder = get_embeddings()
        vs = ensure_index(embedder)
        retriever = get_retriever(vs, req.params.top_k)
        runnable, retrieve = build_rag_chain(llm, retriever, system_prompt)
        docs = retrieve(req.message, hyde=req.params.hyde)
        resp_text = runnable({"question": req.message, "docs": docs})
        if req.params.show_citations:
            citations = [
                Citation(
                    source=d.metadata.get("source", ""),
                    meta=d.metadata,
                    snippet=d.page_content[:200],
                    score=None,
                )
                for d in docs
            ]
    else:
        resp_text = str(llm.invoke(req.message).content)

    trace = Trace(mode=req.mode, used_rag=used_rag, used_tools=used_tools, tokens=None)
    return ChatResponse(answer=resp_text, citations=citations, trace=trace, structured=structured_obj)


@app.post("/api/chat/stream")
def chat_stream(req: ChatRequest, _auth: None = Depends(require_key)):
    llm = get_chat_model()
    s = get_settings()

    def event_gen():
        eid = 0
        yielded = False
        try:
            if req.mode == "rag" or req.params.rag_enabled:
                embedder = get_embeddings()
                vs = ensure_index(embedder)
                retriever = get_retriever(vs, req.params.top_k)
                runnable, retrieve = build_rag_chain(llm, retriever, req.params.system_prompt)
                docs = retrieve(req.message, hyde=req.params.hyde)
                text = runnable({"question": req.message, "docs": docs})
                
                chunk_size = 50
                for i in range(0, len(text), chunk_size):
                    eid += 1
                    yield f"id: {eid}\n"
                    yield f"data: {json.dumps(text[i:i+chunk_size])}\n\n"
                    yielded = True
            else:
                last_yield = time.time()
                for chunk in llm.stream(req.message):
                    content = chunk.content
                    if content:
                        eid += 1
                        yield f"id: {eid}\n"
                        yield f"data: {json.dumps(content)}\n\n"
                        last_yield = time.time()
                        yielded = True
                    elif time.time() - last_yield > 3.0:
                        yield ": ping\n\n"
                        last_yield = time.time()
                if not yielded:
                    final = str(llm.invoke(req.message).content)
                    if final:
                        eid += 1
                        yield f"id: {eid}\n"
                        yield f"data: {json.dumps(final)}\n\n"
        except Exception as e:
            import traceback
            traceback.print_exc()
            err_msg = f"Error: {str(e)}"
            yield f"data: {json.dumps(err_msg)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )

@app.get("/api/chat/stream")
def chat_stream_get(
    q: str = Query(""),
    mode: str = Query("llm"),
    sid: str = Query("1"),
    _auth: None = Depends(require_key),
):
    llm = get_chat_model()
    s = get_settings()
    def event_gen():
        eid = 0
        yielded = False
        try:
            if mode == "rag":
                embedder = get_embeddings()
                vs = ensure_index(embedder)
                retriever = get_retriever(vs, 4)
                runnable, retrieve = build_rag_chain(llm, retriever, None)
                docs = retrieve(q, hyde=False)
                text = runnable({"question": q, "docs": docs})
                chunk_size = 50
                for i in range(0, len(text), chunk_size):
                    eid += 1
                    yield f"id: {eid}\n"
                    yield f"data: {json.dumps(text[i:i+chunk_size])}\n\n"
                    yielded = True
            else:
                last_yield = time.time()
                for chunk in llm.stream(q):
                    content = chunk.content
                    if content:
                        eid += 1
                        yield f"id: {eid}\n"
                        yield f"data: {json.dumps(content)}\n\n"
                        last_yield = time.time()
                        yielded = True
                    elif time.time() - last_yield > 3.0:
                        yield ": ping\n\n"
                        last_yield = time.time()
                if not yielded:
                    final = str(llm.invoke(q).content)
                    if final:
                        eid += 1
                        yield f"id: {eid}\n"
                        yield f"data: {json.dumps(final)}\n\n"
        except Exception as e:
            import traceback
            traceback.print_exc()
            err_msg = f"Error: {str(e)}"
            yield f"data: {json.dumps(err_msg)}\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )

@app.get("/api/sessions")
def sessions_list(_auth: None = Depends(require_key)):
    return {"sessions": list_sessions()}


@app.post("/api/sessions")
def sessions_create(_auth: None = Depends(require_key)):
    return create_session()


@app.delete("/api/sessions/{sid}")
def sessions_delete(sid: str, _auth: None = Depends(require_key)):
    delete_session(sid)
    clear_memory(sid)
    return {"ok": True}


@app.post("/api/sessions/{sid}/clear")
def sessions_clear(sid: str, _auth: None = Depends(require_key)):
    clear_memory(sid)
    return {"ok": True}


@app.post("/api/batch")
def batch(reqs: List[ChatRequest], _auth: None = Depends(require_key)):
    return [chat(r) for r in reqs]
