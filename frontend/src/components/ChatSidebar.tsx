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
    <div className="w-96 border-l border-gray-200/80 dark:border-white/[0.07] bg-white/70 dark:bg-[#1c1c1e]/70 backdrop-blur-xl flex flex-col shrink-0 overflow-hidden h-full">
      {/* Moment zone */}
      {moment > 0 && (
        <div className="px-4 py-3.5 border-b border-blue-100 dark:border-[#0a84ff]/20 bg-blue-50/60 dark:bg-[#0a84ff]/[0.08] shrink-0">
          <p className="text-[10px] font-semibold text-blue-400 dark:text-[#0a84ff] uppercase tracking-widest mb-1">
            Moment {moment}
          </p>
          <p className="text-[15px] font-semibold text-blue-700 dark:text-[#64b5f6] leading-snug">{moment_title}</p>
          <p className="text-[12px] text-blue-500/80 dark:text-[#64b5f6]/60 mt-1 leading-relaxed">{moment_summary}</p>
        </div>
      )}

      {/* Chat list */}
      <div className="themed-scroll flex-1 overflow-y-auto px-3 py-3 space-y-1.5 min-h-0">
        <p className="text-[10px] font-semibold text-gray-400 dark:text-gray-600 uppercase tracking-widest px-1 pb-2">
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
                'w-full text-left rounded-xl px-3 py-2.5 space-y-1',
                'border transition-colors duration-150',
                isEvidence
                  ? 'bg-amber-50 dark:bg-amber-950/30 border-amber-200 dark:border-amber-800/50 hover:bg-amber-100/70 dark:hover:bg-amber-950/50'
                  : 'bg-white dark:bg-[#2c2c2e] border-gray-200/80 dark:border-white/[0.06] hover:bg-gray-50 dark:hover:bg-[#3a3a3c]',
                isSelected ? 'ring-2 ring-[#0071e3]/50 dark:ring-[#0a84ff]/50 ring-offset-1 dark:ring-offset-[#1c1c1e]' : '',
              ].join(' ')}
            >
              <div className="flex items-baseline gap-2">
                <span className="text-[13px] font-semibold text-gray-800 dark:text-[#f5f5f7]">{msg.author_name || msg.author_id}</span>
                <span className="text-[11px] text-gray-400 dark:text-gray-600">{fmt(msg.timestamp)}</span>
                {isEvidence && (
                  <span className="ml-auto text-[10px] font-semibold text-amber-500 dark:text-amber-400 uppercase tracking-wide">evidence</span>
                )}
              </div>
              <p className="text-[13px] text-gray-500 dark:text-gray-400 leading-relaxed line-clamp-3">{msg.text}</p>
            </button>
          )
        })}
      </div>

      {/* JSON inspector */}
      {selected && (
        <div className="border-t border-gray-200 dark:border-white/[0.07] bg-gray-50 dark:bg-[#1c1c1e] shrink-0 max-h-56 flex flex-col">
          <div className="flex items-center justify-between px-3 py-2 border-b border-gray-200/80 dark:border-white/[0.06]">
            <span className="text-[11px] font-medium text-gray-400 dark:text-gray-500 font-mono truncate">{selected.id}</span>
            <button
              onClick={() => setSelected(null)}
              className="text-[11px] text-gray-400 dark:text-gray-500 hover:text-gray-600 dark:hover:text-gray-300 transition-colors ml-2 shrink-0"
            >
              ✕ dismiss
            </button>
          </div>
          <pre className="themed-scroll overflow-auto px-3 py-2 text-[11px] text-blue-600 dark:text-[#0a84ff] font-mono leading-relaxed flex-1">
            {JSON.stringify(selected, null, 2)}
          </pre>
        </div>
      )}
    </div>
  )
}
