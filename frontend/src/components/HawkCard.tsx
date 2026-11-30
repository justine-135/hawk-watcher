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
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -12, scale: 0.97 }}
      transition={{ duration: 0.3, ease: [0.23, 1, 0.32, 1] }}
      className="rounded-2xl border border-gray-200/60 dark:border-white/[0.07] bg-white dark:bg-[#2c2c2e] p-4 shadow-sm dark:shadow-none space-y-3"
    >
      {/* header */}
      <div className="flex items-start justify-between gap-2">
        <div className="space-y-0.5 min-w-0">
          <p className="text-[11px] text-gray-400 dark:text-gray-500 font-mono tracking-tight">
            {block.id} · v{block.version}
          </p>
          <p className="text-[15px] font-semibold text-gray-900 dark:text-[#f5f5f7] leading-snug">
            {block.goal || <span className="italic text-gray-400 dark:text-gray-600 font-normal text-[14px]">No goal set</span>}
          </p>
        </div>
        <AnimatePresence mode="wait">
          <motion.div
            key={block.status}
            initial={{ opacity: 0, scale: 0.88 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.88 }}
            transition={{ duration: 0.18, ease: [0.23, 1, 0.32, 1] }}
          >
            <Badge value={block.status} />
          </motion.div>
        </AnimatePresence>
      </div>

      {/* blocked banner */}
      {isBlocked && (
        <div className="rounded-lg bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900/60 px-3 py-1.5 text-[12px] font-medium text-red-500 dark:text-red-400">
          BLOCKED: {block.blocked_sources.join(', ')} cannot be read
        </div>
      )}

      {/* items */}
      {Object.entries(block.items).map(([name, item]) => (
        <div key={name} className="rounded-xl bg-gray-50 dark:bg-[#3a3a3c] px-3 py-2.5 space-y-1.5">
          <div className="flex items-center gap-2">
            <span className="text-[12px] font-medium text-gray-500 dark:text-gray-400 capitalize">
              {name.replace(/_/g, ' ')}
            </span>
            <AnimatePresence mode="wait">
              <motion.div
                key={item.value}
                initial={{ opacity: 0, scale: 0.88 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.88 }}
                transition={{ duration: 0.18, ease: [0.23, 1, 0.32, 1] }}
              >
                <Badge value={item.value} />
              </motion.div>
            </AnimatePresence>
          </div>
          {item.proof_quote && (
            <p className="text-[12px] text-gray-500 dark:text-gray-400 italic leading-relaxed">
              "{item.proof_quote}"
              {item.proof_author && (
                <span className="not-italic text-gray-400 dark:text-gray-500 ml-1">— {item.proof_author}</span>
              )}
            </p>
          )}
        </div>
      ))}

      {/* last checked */}
      <p className={`text-[11px] ${block.last_checked_overdue ? 'text-red-500 dark:text-red-400' : 'text-gray-400 dark:text-gray-500'}`}>
        Last checked: {fmt(block.last_checked)}
        {block.last_checked_overdue && ' ⚠ overdue'}
      </p>
    </motion.div>
  )
}
