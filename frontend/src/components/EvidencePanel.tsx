import { motion, AnimatePresence } from 'framer-motion'
import { EvidenceMessage } from '../types'

interface EvidencePanelProps {
  messages: EvidenceMessage[]
  proofQuotes: string[]
}

function highlight(text: string, quotes: string[]): React.ReactNode {
  if (!quotes.length) return text
  // Highlight the first matching quote
  for (const q of quotes) {
    if (!q) continue
    const idx = text.indexOf(q)
    if (idx === -1) continue
    return (
      <>
        {text.slice(0, idx)}
        <mark className="bg-amber-400/30 text-amber-200 rounded px-0.5">{q}</mark>
        {text.slice(idx + q.length)}
      </>
    )
  }
  return text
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

export function EvidencePanel({ messages, proofQuotes }: EvidencePanelProps) {
  if (!messages.length) return null

  return (
    <AnimatePresence>
      <motion.div
        key={messages.map(m => m.id).join(',')}
        initial={{ opacity: 0, x: 16 }}
        animate={{ opacity: 1, x: 0 }}
        exit={{ opacity: 0, x: 16 }}
        transition={{ duration: 0.3 }}
        className="space-y-2"
      >
        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Evidence</p>
        {messages.map(msg => (
          <div key={msg.id} className="rounded-xl bg-gray-800 border border-gray-700 px-4 py-3 space-y-1">
            <div className="flex items-baseline gap-2">
              <span className="text-xs font-semibold text-gray-200">{msg.author_name}</span>
              <span className="text-xs text-gray-500">{fmt(msg.timestamp)}</span>
              <span className="text-xs text-gray-600 font-mono">#{msg.thread_id}</span>
            </div>
            <p className="text-sm text-gray-300 leading-relaxed">
              {highlight(msg.text, proofQuotes)}
            </p>
          </div>
        ))}
      </motion.div>
    </AnimatePresence>
  )
}
