import React, { useEffect, useState, useRef } from "react"
import { chat, chatStream, type ChatParams, type ChatRequest, ingestUpload, rebuildIndex } from "../api/client"
import { ChatStream } from "../components/ChatStream"
import { ControlPanel } from "../components/ControlPanel"
import { CitationPanel } from "../components/CitationPanel"
import { SessionList } from "../components/SessionList"

export function Chat() {
  const [sessions, setSessions] = useState<{ id: string; name: string }[]>([{ id: "1", name: "默认" }])
  const [sid, setSid] = useState("1")
  const [text, setText] = useState("")
  const [input, setInput] = useState("")
  const [mode, setMode] = useState<"llm" | "rag" | "agent" | "structured">("llm")
  const [params, setParams] = useState<ChatParams>({
    temperature: 0.7,
    top_p: 1,
    max_tokens: undefined,
    system_prompt: undefined,
    rag_enabled: false,
    top_k: 4,
    score_threshold: 0,
    hyde: false,
    tools_enabled: false,
    show_citations: true,
    structured_enabled: false,
  })
  const [citations, setCitations] = useState<any[] | undefined>(undefined)
  const [isLoading, setIsLoading] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const fileInputRef = useRef<HTMLInputElement | null>(null)

  const send = async () => {
    if (!input.trim() || isLoading || isUploading) return
    setIsLoading(true)
    const trimmed = input.trim()
    const req: ChatRequest = { session_id: sid, message: trimmed, mode, params }
    setCitations(undefined)
    setText(prev => (prev ? prev + "\n\n" : "") + `你：${trimmed}\n助手：`)
    setInput("")

    chatStream(
      req,
      (t) => setText((prev) => prev + String(t)),
      async () => {
        try {
          if (params.show_citations) {
            const r = await chat(req)
            setCitations(r.citations)
          }
        } catch (e) {
          console.error("Chat citations error:", e)
        } finally {
          setIsLoading(false)
        }
      }
    ).catch((e) => {
      console.error("Chat stream error:", e)
      setText(prev => prev + `\n\n请求失败：${(e as any)?.message ?? e}`)
      setIsLoading(false)
    })
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault()
        send()
    }
  }

  return (
    <div className="flex h-screen w-screen bg-gray-950 text-gray-100 overflow-hidden font-sans selection:bg-blue-500/30">
      {/* Sidebar */}
      <div className="w-64 flex-shrink-0 border-r border-gray-800 bg-gray-900/50 hidden md:block">
        <SessionList
            sessions={sessions}
            current={sid}
            onSelect={(id) => setSid(id)}
            onNew={() => {
            const id = String(sessions.length + 1)
            setSessions([...sessions, { id, name: "会话 " + id }])
            setSid(id)
            }}
        />
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col min-w-0 bg-gray-900 relative">
        {/* Header */}
        <header className="h-16 border-b border-gray-800 flex items-center justify-between px-6 bg-gray-900/80 backdrop-blur z-10">
            <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center font-bold text-white text-sm">
                    BI
                </div>
                <h1 className="font-semibold text-lg tracking-tight">ChatBI</h1>
            </div>
            <div className="flex items-center gap-3 bg-gray-800 p-1 rounded-lg border border-gray-700">
                {(["llm", "rag", "agent", "structured"] as const).map((m) => (
                    <button
                        key={m}
                        onClick={() => setMode(m)}
                        className={`px-3 py-1 rounded-md text-xs font-medium transition-all ${
                            mode === m 
                            ? "bg-gray-700 text-white shadow-sm" 
                            : "text-gray-400 hover:text-gray-200"
                        }`}
                    >
                        {m.toUpperCase()}
                    </button>
                ))}
            </div>
        </header>

        {/* Chat Stream */}
        <ChatStream text={text} />

        {/* Citations Overlay/Bottom Area */}
        {citations && (
            <div className="px-6 md:px-8 pb-2 max-w-4xl mx-auto w-full">
                <CitationPanel citations={citations} />
            </div>
        )}

        {/* Input Area */}
        <div className="p-6 pt-4 border-t border-gray-800 bg-gray-900 z-10">
          <div className="relative flex gap-4 max-w-4xl mx-auto w-full">
            <div className="relative w-full">
                <textarea
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask anything..."
                    className="w-full bg-gray-800 text-white rounded-xl border border-gray-700 p-4 pr-14 focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500 outline-none resize-none shadow-lg min-h-[56px] max-h-48 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-600 transition-all placeholder:text-gray-500"
                    rows={1}
                    style={{ height: input.split('\n').length > 1 ? 'auto' : '56px' }}
                />
                <input
                  type="file"
                  ref={fileInputRef}
                  className="hidden"
                  onChange={async (e) => {
                    const f = e.target.files?.[0]
                    if (!f) return
                    setIsUploading(true)
                    try {
                      const r = await ingestUpload(f)
                      if (r?.ok) {
                        setText(prev => prev + `\n[已上传: ${f.name}]`)
                        await rebuildIndex()
                        setText(prev => prev + `\n[索引已重建，可进行RAG检索]`)
                      } else {
                        setText(prev => prev + `\n[上传失败: ${f.name}]`)
                      }
                    } catch (err) {
                      setText(prev => prev + `\n[上传异常: ${(err as any)?.message ?? 'unknown'}]`)
                    } finally {
                      setIsUploading(false)
                      if (fileInputRef.current) fileInputRef.current.value = ""
                    }
                  }}
                />
                <button 
                    onClick={send}
                    disabled={isLoading || isUploading || !input.trim()}
                    className={`absolute right-2 bottom-2 p-2 rounded-lg transition-all ${
                        input.trim() 
                        ? "bg-blue-600 hover:bg-blue-700 text-white shadow-md" 
                        : "bg-gray-700 text-gray-500 cursor-not-allowed"
                    }`}
                >
                    {isLoading ? (
                        <svg className="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                        </svg>
                    ) : (
                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-5 h-5">
                            <path d="M3.478 2.405a.75.75 0 00-.926.94l2.432 7.905H13.5a.75.75 0 010 1.5H4.984l-2.432 7.905a.75.75 0 00.926.94 60.519 60.519 0 0018.445-8.986.75.75 0 000-1.218A60.517 60.517 0 003.478 2.405z" />
                        </svg>
                    )}
                </button>
                <button
                  onClick={() => fileInputRef.current?.click()}
                  disabled={isUploading}
                  className={`absolute right-12 bottom-2 p-2 rounded-lg transition-all ${
                    isUploading ? "bg-gray-700 text-gray-500 cursor-not-allowed" : "bg-gray-700 text-gray-300 hover:text-white"
                  }`}
                  title="上传文件用于RAG"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-5 h-5">
                    <path d="M8 7a5 5 0 019.9-.9l.1.9v8a5 5 0 11-10 0V8a3 3 0 015.995-.176L13 8v7a1 1 0 11-2 0V8a1 1 0 012 0v7a3 3 0 106 0V8a7 7 0 00-14 0v8a7 7 0 0014 0V8h2v8a9 9 0 11-18 0V8a5 5 0 0110 0v7a5 5 0 11-10 0V8h2v7a3 3 0 106 0V8a5 5 0 10-10 0v7h2V8z" />
                  </svg>
                </button>
            </div>
          </div>
          <div className="text-center mt-3">
            <p className="text-[10px] text-gray-500 uppercase tracking-widest">Powered by Trae ChatBI</p>
          </div>
        </div>
      </div>

      {/* Right Control Panel */}
      <div className="w-80 flex-shrink-0 border-l border-gray-800 bg-gray-900/50 hidden lg:block">
        <ControlPanel params={params} onChange={setParams} />
      </div>
    </div>
  )
}
