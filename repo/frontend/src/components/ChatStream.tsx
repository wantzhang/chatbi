import React, { useEffect, useRef } from "react"

export function ChatStream({ text }: { text: string }) {
  const ref = useRef<HTMLDivElement>(null)
  
  useEffect(() => {
    if (ref.current) {
        ref.current.scrollTop = ref.current.scrollHeight
    }
  }, [text])

  return (
    <div 
        ref={ref} 
        className="flex-1 overflow-y-auto p-4 md:p-8 space-y-4 scrollbar-thin scrollbar-thumb-gray-700 scrollbar-track-transparent scroll-smooth"
    >
      {text ? (
        <div className="max-w-4xl mx-auto">
            <div className="bg-gray-800/40 text-gray-100 rounded-2xl p-6 shadow-sm border border-gray-700/50 leading-relaxed whitespace-pre-wrap font-sans text-base">
                {text}
            </div>
        </div>
      ) : (
        <div className="h-full flex flex-col items-center justify-center text-gray-500 gap-6 opacity-50">
            <div className="w-24 h-24 rounded-full bg-gray-800 flex items-center justify-center text-4xl shadow-inner">
                🤖
            </div>
            <div className="text-center space-y-2">
                <p className="text-xl font-medium text-gray-400">What can I help you with?</p>
                <p className="text-sm">Select a mode and start a conversation.</p>
            </div>
        </div>
      )}
    </div>
  )
}
