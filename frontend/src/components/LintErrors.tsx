interface LintErrorsProps {
  errors: string[]
}

export function LintErrors({ errors }: LintErrorsProps) {
  if (!errors.length) return null
  return (
    <div className="rounded-2xl border border-red-200 dark:border-red-900/60 bg-red-50 dark:bg-red-950/30 p-4 space-y-2">
      <p className="text-[10px] font-semibold text-red-400 dark:text-red-500 uppercase tracking-widest">Lint errors</p>
      <ul className="space-y-1">
        {errors.map((e, i) => (
          <li key={i} className="flex items-start gap-2 text-[13px] text-red-500 dark:text-red-400">
            <span className="mt-0.5 shrink-0 text-red-400 dark:text-red-500">✕</span>
            {e}
          </li>
        ))}
      </ul>
    </div>
  )
}
