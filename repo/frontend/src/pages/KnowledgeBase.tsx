import React, { useState } from "react"

export function KnowledgeBase() {
  const [path, setPath] = useState("")
  const [status, setStatus] = useState<any>(null)

  const ingestDir = async () => {
    const r = await fetch("http://localhost:8000/api/ingest/dir", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path, rebuild: true, chunk_size: 1000, chunk_overlap: 200 }),
    })
    setStatus(await r.json())
  }

  const indexStatus = async () => {
    const r = await fetch("http://localhost:8000/api/index/status")
    setStatus(await r.json())
  }

  return (
    <div style={{ padding: 12 }}>
      <h3>知识库</h3>
      <div>
        <input value={path} onChange={(e) => setPath(e.target.value)} placeholder="目录路径" />
        <button onClick={ingestDir}>导入目录</button>
        <button onClick={indexStatus}>索引状态</button>
      </div>
      <pre>{JSON.stringify(status, null, 2)}</pre>
    </div>
  )
}
