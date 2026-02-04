export type ChatParams = {
  temperature: number
  top_p: number
  max_tokens?: number
  system_prompt?: string
  rag_enabled: boolean
  top_k: number
  score_threshold: number
  hyde: boolean
  tools_enabled: boolean
  show_citations: boolean
  structured_enabled: boolean
}

export type ChatRequest = {
  session_id: string
  message: string
  mode: "llm" | "rag" | "agent" | "structured"
  params: ChatParams
}

export async function ingestUpload(file: File) {
  const fd = new FormData()
  fd.append("file", file)
  const r = await fetch("/api/ingest/upload", { method: "POST", body: fd })
  const j = await r.json().catch(() => ({ ok: false }))
  return j
}

export async function rebuildIndex() {
  await fetch("/api/index/rebuild", { method: "POST" })
}

export async function chat(req: ChatRequest) {
  const r = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  })
  try {
    const ct = r.headers.get("content-type") || ""
    if (ct.includes("application/json")) {
      return await r.json()
    }
    const text = await r.text()
    return { answer: text, citations: undefined, trace: undefined, structured: undefined }
  } catch {
    const text = await r.text().catch(() => "")
    return { answer: text || "", citations: undefined, trace: undefined, structured: undefined }
  }
}

export async function chatStream(req: ChatRequest, onChunk: (t: string) => void, onDone: () => void): Promise<void> {
  const fallbackFetch = async () => {
    const res = await fetch("/api/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "text/event-stream" },
      body: JSON.stringify(req),
    })
    if (!res.ok || !res.body) {
      throw new Error("stream_unavailable")
    }
    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ""
    try {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const events = buffer.split("\n\n")
        buffer = events.pop() || ""
        for (const evt of events) {
          const parts = evt.split("\n")
          for (const ln of parts) {
            if (ln.startsWith("data: ")) {
              const payload = ln.slice(6)
              if (payload === "[DONE]") {
                onDone()
              } else {
                try {
                  onChunk(JSON.parse(payload))
                } catch {
                  onChunk(payload)
                }
              }
            }
            // ignore other fields like id:, :comment heartbeats
          }
        }
      }
    } finally {
      reader.releaseLock()
    }
    onDone()
  }
  try {
    const url = `/api/chat/stream?q=${encodeURIComponent(req.message)}&mode=${req.mode}&sid=${encodeURIComponent(req.session_id)}`
    const es = new EventSource(url)
    es.onmessage = (ev) => {
      const payload = ev.data
      if (payload === "[DONE]") {
        es.close()
        onDone()
      } else {
        try {
          onChunk(JSON.parse(payload))
        } catch {
          onChunk(payload)
        }
      }
    }
    es.onerror = () => {
      es.close()
      // fallback to fetch POST streaming
      fallbackFetch().catch(async () => {
        const r = await chat(req)
        onChunk(typeof r === "string" ? r : r.answer ?? "")
        onDone()
      })
    }
  } catch {
    await fallbackFetch().catch(async () => {
      const r = await chat(req)
      onChunk(typeof r === "string" ? r : r.answer ?? "")
      onDone()
    })
  }
}
