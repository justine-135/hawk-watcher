import { HTMLAttributes } from 'react'

const VALUE_COLORS: Record<string, string> = {
  confirmed: 'bg-emerald-500/20 text-emerald-300 ring-emerald-500/30',
  claimed_done: 'bg-amber-500/20 text-amber-300 ring-amber-500/30',
  link_only: 'bg-sky-500/20 text-sky-300 ring-sky-500/30',
  submitted: 'bg-indigo-500/20 text-indigo-300 ring-indigo-500/30',
  unknown: 'bg-gray-500/20 text-gray-400 ring-gray-500/30',
  unclear: 'bg-gray-500/20 text-gray-400 ring-gray-500/30',
  draft: 'bg-purple-500/20 text-purple-300 ring-purple-500/30',
  live: 'bg-emerald-500/20 text-emerald-300 ring-emerald-500/30',
  in_review: 'bg-amber-500/20 text-amber-300 ring-amber-500/30',
  stopped: 'bg-gray-600/40 text-gray-400 ring-gray-600/40',
  blocked: 'bg-red-500/20 text-red-300 ring-red-500/30',
}

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  value: string
  label?: string
}

export function Badge({ value, label, className = '', ...props }: BadgeProps) {
  const color = VALUE_COLORS[value] ?? 'bg-gray-500/20 text-gray-400 ring-gray-500/30'
  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${color} ${className}`}
      {...props}
    >
      {label ?? value}
    </span>
  )
}
