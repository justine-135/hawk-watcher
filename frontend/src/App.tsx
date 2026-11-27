import { useEffect, useRef, useState, useCallback } from 'react'
import { AnimatePresence } from 'framer-motion'
import { DemoState, BlockState } from './types'
import { HawkCard } from './components/HawkCard'
import { EvidencePanel } from './components/EvidencePanel'
import { LintErrors } from './components/LintErrors'

const COLUMNS = [
  { key: 'needs_attention', label: 'Needs Attention', statuses: ['draft', 'blocked'] },
  { key: 'watching', label: 'Watching', statuses: ['live', 'in_review'] },
  { key: 'stopped', label: 'Stopped', statuses: ['stopped'] },
]

function blocksForColumn(blocks: BlockState[], statuses: string[]): BlockState[] {
  return blocks.filter(b => statuses.includes(b.status) || (statuses.includes('blocked') && b.blocked_sources.length > 0 && b.status !== 'stopped'))
}

const EMPTY_STATE: DemoState = {
  moment: 0,
  moment_title: 'Before demo',
  moment_summary: 'Press Next → to begin.',
  blocks: [],
  evidence_messages: [],
  lint_errors: [],
  done: false,
}

export default function App() {
  const [state, setState] = useState<DemoState>(EMPTY_STATE)
  const [loading, setLoading] = useState(false)
  const esRef = useRef<EventSource | null>(null)

  // SSE connection with auto-reconnect
  const connectSSE = useCallback(() => {
    if (esRef.current) {
      esRef.current.close()
    }
    const es = new EventSource('/stream')
    esRef.current = es

    es.onmessage = (e) => {
      try {
        setState(JSON.parse(e.data))
      } catch { /* ignore */ }
    }

    es.onerror = () => {
      es.close()
      esRef.current = null
      // exponential-backoff reconnect
      setTimeout(connectSSE, 2000)
    }
  }, [])

  useEffect(() => {
    connectSSE()
    return () => esRef.current?.close()
  }, [connectSSE])

  const callPost = useCallback(async (path: string) => {
    setLoading(true)
    try {
      const r = await fetch(path, { method: 'POST' })
      if (r.ok) setState(await r.json())
    } finally {
      setLoading(false)
    }
  }, [])

  const proofQuotes = state.blocks.flatMap(b =>
    Object.values(b.items).map(i => i.proof_quote).filter(Boolean)
  )

  return (
    <div className="min-h-screen flex flex-col">
      {/* top bar */}
      <header className="border-b border-gray-800 px-6 py-4 flex items-center justify-between">
        <div>
          <h1 className="text-lg font-bold tracking-tight">Hawk</h1>
          <p className="text-xs text-gray-500">Mobile App Test Access Watcher</p>
        </div>
        <div className="text-right">
          <p className="text-sm font-semibold text-gray-200">
            {state.moment > 0 ? `Moment ${state.moment}: ${state.moment_title}` : 'Ready'}
          </p>
          <p className="text-xs text-gray-400 max-w-sm">{state.moment_summary}</p>
        </div>
      </header>

      {/* main layout */}
      <div className="flex flex-1 overflow-hidden">
        {/* left: 3-column board */}
        <div className="flex-1 flex gap-4 p-6 overflow-auto">
          {COLUMNS.map(col => {
            const colBlocks = blocksForColumn(state.blocks, col.statuses)
            return (
              <div key={col.key} className="flex-1 min-w-0 space-y-3">
                <div className="flex items-center gap-2 pb-1 border-b border-gray-800">
                  <h2 className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                    {col.label}
                  </h2>
                  <span className="text-xs text-gray-600">{colBlocks.length}</span>
                </div>
                <AnimatePresence>
                  {colBlocks.map(block => (
                    <HawkCard
                      key={`${block.id}-v${block.version}`}
                      layoutId={`${block.id}-v${block.version}`}
                      block={block}
                    />
                  ))}
                </AnimatePresence>
                {col.key === 'needs_attention' && state.lint_errors.length > 0 && (
                  <LintErrors errors={state.lint_errors} />
                )}
              </div>
            )
          })}
        </div>

        {/* right: evidence panel */}
        {state.evidence_messages.length > 0 && (
          <div className="w-80 border-l border-gray-800 p-5 overflow-auto space-y-4 shrink-0">
            <EvidencePanel messages={state.evidence_messages} proofQuotes={proofQuotes} />
          </div>
        )}
      </div>

      {/* bottom controls */}
      <footer className="border-t border-gray-800 px-6 py-4 flex items-center justify-between">
        <button
          onClick={() => callPost('/restart')}
          disabled={loading}
          className="text-xs text-gray-500 hover:text-gray-300 transition-colors disabled:opacity-40"
        >
          Restart
        </button>
        <button
          onClick={() => callPost('/next')}
          disabled={loading || state.done || state.moment >= 7}
          className="rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:bg-gray-700 disabled:text-gray-500 px-6 py-2.5 text-sm font-semibold transition-colors disabled:cursor-not-allowed"
        >
          {state.done ? 'Done ✓' : 'Next →'}
        </button>
      </footer>
    </div>
  )
}
