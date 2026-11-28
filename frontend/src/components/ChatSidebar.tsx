import { useState } from 'react'
import { RawMessage } from '../types'

interface ChatSidebarProps {
  moment: number
  moment_title: string
  moment_summary: string
  messages: RawMessage[]
  evidenceIds: string[]
}

function fmt(iso: string): string {
  try {
    return new Date(iso).toLocaleString(undefined, {
      month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit',
    })
  } catch {
    return iso
  }
}

export function ChatSidebar({ moment, moment_title, moment_summary, messages, evidenceIds }: ChatSidebarProps) {
  const [selected, setSelected] = useState<RawMessage | null>(null)
  const evidenceSet = new Set(evidenceIds)

  return (
    <div className="w-96 border-l border-gray-800 flex flex-col shrink-0 overflow-hidden h-full">
      {/* Moments zone */}
      {moment > 0 && (
        <div className="px-4 py-3 border-b border-indigo-900 bg-indigo-950/60 shrink-0">
          <p className="text-xs font-semibold text-indigo-400 uppercase tracking-wider mb-1">
            Moment {moment}
          </p>
          <p className="text-sm font-semibold text-indigo-200 leading-snug">{moment_title}</p>
          <p className="text-xs text-indigo-300/70 mt-0.5 leading-relaxed">{moment_summary}</p>
        </div>
      )}

      {/* Chat list */}
      <div className="flex-1 overflow-y-auto px-3 py-3 space-y-2 min-h-0">
        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider px-1 pb-1">
          Messages
        </p>
        {messages.map(msg => {
          const isEvidence = evidenceSet.has(msg.id)
          const isSelected = selected?.id === msg.id
          return (
            <button
              key={msg.id}
              onClick={() => setSelected(isSelected ? null : msg)}
              className={[
                'w-full text-left rounded-xl px-3 py-2.5 space-y-1 transition-colors',
                isEvidence
                  ? 'bg-amber-950/40 border border-amber-600/50 hover:bg-amber-900/40'
                  : 'bg-gray-800 border border-gray-700 hover:bg-gray-750',
                isSelected ? 'ring-1 ring-indigo-500' : '',
              ].join(' ')}
            >
              <div className="flex items-baseline gap-2">
                <span className="text-xs font-semibold text-gray-200">{msg.author_name || msg.author_id}</span>
                <span className="text-xs text-gray-500">{fmt(msg.timestamp)}</span>
                {isEvidence && (
                  <span className="ml-auto text-xs font-semibold text-amber-400">evidence</span>
                )}
              </div>
              <p className="text-sm text-gray-300 leading-relaxed line-clamp-3">{msg.text}</p>
            </button>
          )
        })}
      </div>

      {/* JSON inspector */}
      {selected && (
        <div className="border-t border-gray-700 bg-gray-900 shrink-0 max-h-56 flex flex-col">
          <div className="flex items-center justify-between px-3 py-2 border-b border-gray-800">
            <span className="text-xs font-semibold text-gray-400 font-mono">{selected.id}</span>
            <button
              onClick={() => setSelected(null)}
              className="text-xs text-gray-500 hover:text-gray-200 transition-colors"
            >
              ✕ dismiss
            </button>
          </div>
          <pre className="overflow-auto px-3 py-2 text-xs text-green-300 font-mono leading-relaxed flex-1">
            {JSON.stringify(selected, null, 2)}
          </pre>
        </div>
      )}
    </div>
  )
}
