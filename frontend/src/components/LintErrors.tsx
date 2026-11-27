interface LintErrorsProps {
  errors: string[]
}

export function LintErrors({ errors }: LintErrorsProps) {
  if (!errors.length) return null
  return (
    <div className="rounded-xl border border-red-800/50 bg-red-950/40 p-4 space-y-2">
      <p className="text-xs font-semibold text-red-400 uppercase tracking-wider">Lint errors</p>
      <ul className="space-y-1">
        {errors.map((e, i) => (
          <li key={i} className="flex items-start gap-2 text-sm text-red-300">
            <span className="mt-0.5 shrink-0 text-red-500">✕</span>
            {e}
          </li>
        ))}
      </ul>
    </div>
  )
}
