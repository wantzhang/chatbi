import React from "react"

export function CitationPanel({
  citations,
}: {
  citations: { source: string; snippet: string; score?: number }[] | undefined
}) {
  if (!citations || citations.length === 0) return null
  return (
    <div className="mt-6 border-t border-gray-800 pt-4 animate-in fade-in duration-300">
      <h4 className="text-sm font-semibold text-gray-300 mb-3 flex items-center gap-2">
        <span className="text-blue-400">📚</span> 引用来源
      </h4>
      <div className="grid gap-3 grid-cols-1">
        {citations.map((c, i) => (
          <div key={i} className="bg-gray-800/40 rounded-lg p-3 border border-gray-700/50 hover:border-gray-600 hover:bg-gray-800 transition-all">
            <div className="flex items-center justify-between mb-1">
                <div className="text-xs font-medium text-blue-400 truncate max-w-[80%]">{c.source}</div>
                {c.score !== undefined && <span className="text-[10px] text-gray-500 bg-gray-900 px-1.5 py-0.5 rounded">{c.score.toFixed(2)}</span>}
            </div>
            <p className="text-xs text-gray-400 leading-relaxed line-clamp-3 font-mono">{c.snippet}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
