import type { MetadataFindings } from "@/types/analysis";

export function MetadataPanel({ metadata }: { metadata: MetadataFindings }) {
  const entries = Object.entries(metadata.raw_tags);

  return (
    <div className="glass-panel rounded-2xl p-6">
      <h3 className="mb-4 font-semibold">Metadata</h3>
      <dl className="space-y-2 text-sm">
        <div className="flex justify-between">
          <dt className="text-[var(--foreground)]/60">EXIF present</dt>
          <dd>{metadata.has_exif ? "Yes" : "No"}</dd>
        </div>
        {metadata.generator_detected && (
          <div className="flex justify-between">
            <dt className="text-[var(--foreground)]/60">Generator detected</dt>
            <dd className="font-medium text-[var(--color-primary)]">{metadata.generator_detected}</dd>
          </div>
        )}
        {metadata.editing_software_detected && (
          <div className="flex justify-between">
            <dt className="text-[var(--foreground)]/60">Editing software</dt>
            <dd>{metadata.editing_software_detected}</dd>
          </div>
        )}
        {metadata.software_tag && (
          <div className="flex justify-between">
            <dt className="text-[var(--foreground)]/60">Software tag</dt>
            <dd className="truncate pl-4">{metadata.software_tag}</dd>
          </div>
        )}
      </dl>
      {entries.length > 0 && (
        <details className="mt-4 text-xs text-[var(--foreground)]/60">
          <summary className="cursor-pointer">Raw tags ({entries.length})</summary>
          <div className="mt-2 max-h-40 space-y-1 overflow-y-auto">
            {entries.map(([key, value]) => (
              <div key={key} className="truncate">
                <span className="font-medium">{key}:</span> {value}
              </div>
            ))}
          </div>
        </details>
      )}
    </div>
  );
}
