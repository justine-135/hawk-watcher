import { useEffect, useRef, useState, useCallback } from 'react'
import { AnimatePresence } from 'framer-motion'
import { DemoState, BlockState } from './types'
import { HawkCard } from './components/HawkCard'
import { ChatSidebar } from './components/ChatSidebar'
import { LintErrors } from './components/LintErrors'
import { useTheme } from './useTheme'

const COLUMNS = [
  { key: 'needs_attention', label: 'Needs Attention' },
  { key: 'watching', label: 'Watching' },
  { key: 'stopped', label: 'Stopped' },
]

function blocksForColumn(blocks: BlockState[], key: string): BlockState[] {
  return blocks.filter(b => b.column === key)
}

const EMPTY_STATE: DemoState = {
  moment: 0,
  moment_title: 'Before demo',
  moment_summary: 'Press Next → to begin.',
  blocks: [],
  evidence_messages: [],
  evidence_message_ids: [],
  all_messages: [],
  lint_errors: [],
  done: false,
}

function SunIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="5" />
      <line x1="12" y1="1" x2="12" y2="3" />
      <line x1="12" y1="21" x2="12" y2="23" />
      <line x1="4.22" y1="4.22" x2="5.64" y2="5.64" />
      <line x1="18.36" y1="18.36" x2="19.78" y2="19.78" />
      <line x1="1" y1="12" x2="3" y2="12" />
      <line x1="21" y1="12" x2="23" y2="12" />
      <line x1="4.22" y1="19.78" x2="5.64" y2="18.36" />
      <line x1="18.36" y1="5.64" x2="19.78" y2="4.22" />
    </svg>
  )
}

function MoonIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
    </svg>
  )
}

export default function App() {
  const [state, setState] = useState<DemoState>(EMPTY_STATE)
  const [loading, setLoading] = useState(false)
  const esRef = useRef<EventSource | null>(null)
  const { theme, toggle } = useTheme()

  const connectSSE = useCallback(() => {
    if (esRef.current) esRef.current.close()
    const es = new EventSource('/stream')
    esRef.current = es
    es.onmessage = (e) => {
      try { setState(JSON.parse(e.data)) } catch { /* ignore */ }
    }
    es.onerror = () => {
      es.close()
      esRef.current = null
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

  return (
    <div className="h-screen flex flex-col overflow-hidden bg-[#f5f5f7] dark:bg-[#1c1c1e]">
      {/* top bar */}
      <header className="border-b border-gray-200/80 dark:border-white/[0.07] bg-white/80 dark:bg-[#1c1c1e]/80 backdrop-blur-xl px-6 py-3.5 flex items-center justify-between shrink-0 z-10">
        <div>
          <h1 className="text-[17px] font-semibold tracking-tight text-gray-900 dark:text-[#f5f5f7]">Hawk</h1>
          <p className="text-[11px] text-gray-400 dark:text-gray-500 tracking-tight mt-0.5">Mobile App Test Access Watcher</p>
        </div>
        <button
          onClick={toggle}
          className="w-8 h-8 rounded-full flex items-center justify-center text-gray-400 dark:text-gray-500 hover:text-gray-600 dark:hover:text-gray-300 hover:bg-gray-100 dark:hover:bg-white/[0.07] transition-colors duration-150"
          aria-label="Toggle theme"
        >
          {theme === 'dark' ? <SunIcon /> : <MoonIcon />}
        </button>
      </header>

      {/* main layout */}
      <div className="flex flex-1 overflow-hidden">
        {/* left: 3-column board */}
        <div className="flex-1 flex gap-4 p-5 overflow-auto">
          {COLUMNS.map(col => {
            const colBlocks = blocksForColumn(state.blocks, col.key)
            return (
              <div key={col.key} className="flex-1 min-w-0 space-y-3">
                <div className="flex items-center gap-2 pb-2">
                  <h2 className="text-[11px] font-semibold text-gray-400 dark:text-gray-500 uppercase tracking-widest">
                    {col.label}
                  </h2>
                  <span className="text-[11px] text-gray-300 dark:text-gray-600 font-medium tabular-nums">{colBlocks.length}</span>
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

        {/* right: chat sidebar */}
        <ChatSidebar
          moment={state.moment}
          moment_title={state.moment_title}
          moment_summary={state.moment_summary}
          messages={state.all_messages}
          evidenceIds={state.evidence_message_ids}
        />
      </div>

      {/* bottom controls */}
      <footer className="border-t border-gray-200/80 dark:border-white/[0.07] bg-white/80 dark:bg-[#1c1c1e]/80 backdrop-blur-xl px-6 py-3.5 flex items-center justify-between shrink-0">
        <button
          onClick={() => callPost('/restart')}
          disabled={loading}
          className="text-[13px] text-gray-400 dark:text-gray-500 hover:text-gray-600 dark:hover:text-gray-300 disabled:opacity-40"
          style={{ transition: 'transform 160ms cubic-bezier(0.23,1,0.32,1), color 150ms ease' }}
          onMouseDown={e => (e.currentTarget.style.transform = 'scale(0.97)')}
          onMouseUp={e => (e.currentTarget.style.transform = '')}
          onMouseLeave={e => (e.currentTarget.style.transform = '')}
        >
          Restart
        </button>
        <button
          onClick={() => callPost('/next')}
          disabled={loading || state.done || state.moment >= 7}
          className="rounded-[10px] bg-[#0071e3] hover:bg-[#0077ed] dark:bg-[#0a84ff] dark:hover:bg-[#1a8fff] disabled:bg-gray-200 dark:disabled:bg-white/[0.07] disabled:text-gray-400 dark:disabled:text-gray-600 px-5 py-2 text-[13px] font-semibold text-white shadow-sm disabled:cursor-not-allowed disabled:shadow-none"
          style={{ transition: 'transform 160ms cubic-bezier(0.23,1,0.32,1), background-color 150ms ease' }}
          onMouseDown={e => (e.currentTarget.style.transform = 'scale(0.97)')}
          onMouseUp={e => (e.currentTarget.style.transform = '')}
          onMouseLeave={e => (e.currentTarget.style.transform = '')}
        >
          {state.done ? 'Done ✓' : 'Next →'}
        </button>
      </footer>
    </div>
  )
}
