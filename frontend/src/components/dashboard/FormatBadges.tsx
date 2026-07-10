import { UPLOAD_EXTENSIONS } from '@/lib/uploadFormats'

export function FormatBadges() {
  return (
    <div className="flex flex-wrap gap-1.5 mt-2">
      {UPLOAD_EXTENSIONS.map((ext) => (
        <span
          key={ext}
          className="text-[10px] font-mono px-2 py-0.5 rounded border border-neutral-200 text-neutral-500 bg-white"
        >
          {ext}
        </span>
      ))}
    </div>
  )
}
