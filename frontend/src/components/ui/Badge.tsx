import { HTMLAttributes } from 'react'

const VALUE_COLORS: Record<string, string> = {
  confirmed:    'bg-emerald-50 text-emerald-600 ring-emerald-200 dark:bg-emerald-950/50 dark:text-emerald-400 dark:ring-emerald-800/60',
  claimed_done: 'bg-amber-50 text-amber-600 ring-amber-200 dark:bg-amber-950/50 dark:text-amber-400 dark:ring-amber-800/60',
  link_only:    'bg-sky-50 text-sky-600 ring-sky-200 dark:bg-sky-950/50 dark:text-sky-400 dark:ring-sky-800/60',
  submitted:    'bg-blue-50 text-blue-500 ring-blue-200 dark:bg-blue-950/50 dark:text-blue-400 dark:ring-blue-800/60',
  unknown:      'bg-gray-100 text-gray-500 ring-gray-200 dark:bg-white/[0.06] dark:text-gray-400 dark:ring-white/[0.08]',
  unclear:      'bg-gray-100 text-gray-500 ring-gray-200 dark:bg-white/[0.06] dark:text-gray-400 dark:ring-white/[0.08]',
  draft:        'bg-purple-50 text-purple-500 ring-purple-200 dark:bg-purple-950/50 dark:text-purple-400 dark:ring-purple-800/60',
  live:         'bg-emerald-50 text-emerald-600 ring-emerald-200 dark:bg-emerald-950/50 dark:text-emerald-400 dark:ring-emerald-800/60',
  in_review:    'bg-amber-50 text-amber-600 ring-amber-200 dark:bg-amber-950/50 dark:text-amber-400 dark:ring-amber-800/60',
  stopped:      'bg-gray-100 text-gray-400 ring-gray-200 dark:bg-white/[0.04] dark:text-gray-600 dark:ring-white/[0.06]',
  blocked:      'bg-red-50 text-red-500 ring-red-200 dark:bg-red-950/50 dark:text-red-400 dark:ring-red-800/60',
}

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  value: string
  label?: string
}

export function Badge({ value, label, className = '', ...props }: BadgeProps) {
  const color = VALUE_COLORS[value] ?? 'bg-gray-100 text-gray-500 ring-gray-200 dark:bg-white/[0.06] dark:text-gray-400 dark:ring-white/[0.08]'
  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-medium ring-1 ring-inset ${color} ${className}`}
      {...props}
    >
      {label ?? value}
    </span>
  )
}
