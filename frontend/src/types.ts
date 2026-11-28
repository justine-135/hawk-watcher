export interface ItemState {
  value: string
  proof_quote: string
  proof_author: string
  proof_link: string
}

export interface BlockState {
  id: string
  version: number
  status: string
  column: string
  goal: string
  items: Record<string, ItemState>
  last_checked: string | null
  last_checked_overdue: boolean
  blocked_sources: string[]
}

export interface EvidenceMessage {
  id: string
  author_id: string
  author_name: string
  timestamp: string
  text: string
  thread_id: string
}

export interface DemoState {
  moment: number
  moment_title: string
  moment_summary: string
  blocks: BlockState[]
  evidence_messages: EvidenceMessage[]
  lint_errors: string[]
  done: boolean
}
