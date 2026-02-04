import React from "react"
import type { ChatParams } from "../api/client"

export function ControlPanel({
  params,
  onChange,
}: {
  params: ChatParams
  onChange: (p: ChatParams) => void
}) {
  const handleChange = (key: keyof ChatParams, value: any) => {
    onChange({ ...params, [key]: value })
  }

  return (
    <div className="flex flex-col gap-6 p-5 bg-gray-900 h-full overflow-y-auto scrollbar-thin scrollbar-thumb-gray-700">
      <div className="flex items-center gap-2 mb-2">
        <h3 className="text-lg font-semibold text-white">设置</h3>
      </div>
      
      <div className="space-y-6">
        {/* Model Parameters */}
        <div className="space-y-4 border-b border-gray-800 pb-6">
            <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Model Parameters</h4>
            
            <div className="space-y-2">
            <div className="flex justify-between">
                <label className="text-sm font-medium text-gray-300">Temperature</label>
                <span className="text-xs text-gray-500 font-mono">{params.temperature}</span>
            </div>
            <input
                type="range"
                min="0"
                max="2"
                step="0.1"
                value={params.temperature}
                onChange={(e) => handleChange("temperature", Number(e.target.value))}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-blue-600"
            />
            </div>

            <div className="space-y-2">
            <div className="flex justify-between">
                <label className="text-sm font-medium text-gray-300">Top K</label>
                <span className="text-xs text-gray-500 font-mono">{params.top_k}</span>
            </div>
            <input
                type="number"
                value={params.top_k}
                onChange={(e) => handleChange("top_k", Number(e.target.value))}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm transition-all"
            />
            </div>
        </div>

        {/* Features */}
        <div className="space-y-3">
           <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">Features</h4>
           {[
             { key: "rag_enabled", label: "RAG Knowledge Base" },
             { key: "hyde", label: "HyDE" },
             { key: "tools_enabled", label: "Function Calling" },
             { key: "structured_enabled", label: "Structured Output" },
           ].map(({ key, label }) => (
             <label key={key} className="flex items-center justify-between cursor-pointer group p-2 -mx-2 rounded hover:bg-gray-800/50 transition-colors">
               <span className="text-sm text-gray-300 group-hover:text-white transition-colors">{label}</span>
               <div className="relative inline-flex items-center cursor-pointer">
                 <input
                   type="checkbox"
                   checked={params[key as keyof ChatParams] as boolean}
                   onChange={(e) => handleChange(key as keyof ChatParams, e.target.checked)}
                   className="sr-only peer"
                 />
                 <div className="w-9 h-5 bg-gray-700 peer-focus:outline-none peer-focus:ring-2 peer-focus:ring-blue-800 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-blue-600"></div>
               </div>
             </label>
           ))}
        </div>
      </div>
    </div>
  )
}
