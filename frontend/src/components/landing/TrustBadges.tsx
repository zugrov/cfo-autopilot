import { TRUST_BADGES } from '@/lib/landing-content'

export function TrustBadges() {
  return (
    <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 mt-5 max-w-lg">
      {TRUST_BADGES.map((badge) => (
        <div
          key={badge.label}
          className="flex flex-col px-3 py-2 rounded-lg border border-neutral-200 bg-white text-center"
        >
          <span className="text-xs font-semibold text-teal">{badge.label}</span>
          <span className="text-[10px] text-neutral-500 mt-0.5 leading-tight">{badge.detail}</span>
        </div>
      ))}
    </div>
  )
}
