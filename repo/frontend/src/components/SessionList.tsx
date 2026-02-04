import React from "react"

export function SessionList({
  sessions,
  current,
  onSelect,
  onNew,
}: {
  sessions: { id: string; name: string }[]
  current?: string
  onSelect: (id: string) => void
  onNew: () => void
}) {
  return (
    <div className="flex flex-col h-full p-4 bg-gray-900">
      <div className="mb-4">
        <button
          onClick={onNew}
          className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors font-medium text-sm"
        >
          <span className="text-lg leading-none">+</span> 新建会话
        </button>
      </div>
      <div className="flex-1 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-700">
        <ul className="space-y-1">
          {sessions.map((s) => (
            <li key={s.id}>
              <button
                className={`w-full text-left px-3 py-3 rounded-lg text-sm transition-all duration-200 ${
                  s.id === current
                    ? "bg-gray-800 text-white font-medium shadow-sm ring-1 ring-gray-700"
                    : "text-gray-400 hover:bg-gray-800/50 hover:text-gray-200"
                }`}
                onClick={() => onSelect(s.id)}
              >
                {s.name}
              </button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
