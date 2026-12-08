import { Sparkles } from "lucide-react";

export function ExplanationCard({ explanation, artifacts }: { explanation: string; artifacts: string[] }) {
  return (
    <div className="glass-panel rounded-2xl p-6">
      <h3 className="mb-3 flex items-center gap-2 font-semibold">
        <Sparkles size={18} className="text-[var(--color-accent)]" />
        Explanation
      </h3>
      <p className="text-sm leading-relaxed text-[var(--foreground)]/80">{explanation}</p>
      {artifacts.length > 0 && (
        <ul className="mt-4 space-y-2">
          {artifacts.map((artifact, i) => (
            <li key={i} className="flex items-start gap-2 text-sm">
              <span className="mt-1.5 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-[var(--color-accent)]" />
              {artifact}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
