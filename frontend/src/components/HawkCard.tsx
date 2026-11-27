import { motion, AnimatePresence } from 'framer-motion'
import { BlockState } from '../types'
import { Badge } from './ui/Badge'

function fmt(iso: string | null): string {
  if (!iso) return '—'
  try {
    return new Date(iso).toLocaleString(undefined, {
      month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit',
    })
  } catch {
    return iso
  }
}

interface HawkCardProps {
  block: BlockState
  layoutId: string
}

export function HawkCard({ block, layoutId }: HawkCardProps) {
  const isBlocked = block.blocked_sources.length > 0

  return (
    <motion.div
      layoutId={layoutId}
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -16 }}
      transition={{ duration: 0.35, ease: 'easeOut' }}
      className="rounded-xl border border-gray-800 bg-gray-900 p-4 shadow-lg space-y-3"
    >
      {/* header */}
      <div className="flex items-start justify-between gap-2">
        <div className="space-y-0.5">
          <p className="text-xs text-gray-500 font-mono">
            {block.id} · v{block.version}
          </p>
          <p className="text-sm font-semibold text-gray-100 leading-snug">
            {block.goal || <span className="italic text-gray-500">No goal set</span>}
          </p>
        </div>
        <AnimatePresence mode="wait">
          <motion.div
            key={block.status}
            initial={{ opacity: 0, scale: 0.85 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.85 }}
            transition={{ duration: 0.2 }}
          >
            <Badge value={block.status} />
          </motion.div>
        </AnimatePresence>
      </div>

      {/* blocked banner */}
      {isBlocked && (
        <div className="rounded-md bg-red-950/50 border border-red-800/50 px-3 py-1.5 text-xs text-red-300">
          BLOCKED: {block.blocked_sources.join(', ')} cannot be read
        </div>
      )}

      {/* items */}
      {Object.entries(block.items).map(([name, item]) => (
        <div key={name} className="rounded-lg bg-gray-800/60 px-3 py-2.5 space-y-1">
          <div className="flex items-center gap-2">
            <span className="text-xs text-gray-400 capitalize">
              {name.replace(/_/g, ' ')}
            </span>
            <AnimatePresence mode="wait">
              <motion.div
                key={item.value}
                initial={{ opacity: 0, scale: 0.85 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.85 }}
                transition={{ duration: 0.2 }}
              >
                <Badge value={item.value} />
              </motion.div>
            </AnimatePresence>
          </div>
          {item.proof_quote && (
            <p className="text-xs text-gray-300 italic leading-relaxed">
              "{item.proof_quote}"
              {item.proof_author && (
                <span className="not-italic text-gray-500 ml-1">— {item.proof_author}</span>
              )}
            </p>
          )}
        </div>
      ))}

      {/* last checked */}
      <p className={`text-xs ${block.last_checked_overdue ? 'text-red-400 animate-pulse_red' : 'text-gray-500'}`}>
        Last checked: {fmt(block.last_checked)}
        {block.last_checked_overdue && ' ⚠ overdue'}
      </p>
    </motion.div>
  )
}
