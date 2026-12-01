import { useProgress } from "~/lib/progress";

export function ProgressBar({
  slugs,
  label,
}: {
  slugs: string[];
  label: string;
}) {
  const { countDone } = useProgress();
  const total = slugs.length;
  const done = countDone(slugs);
  const pct = total === 0 ? 0 : Math.round((done / total) * 100);
  if (total === 0) return null;
  return (
    <div>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          fontSize: 14,
          color: "var(--ink-2)",
          marginBottom: 6,
        }}
      >
        <span>{label}</span>
        <span>
          {done} of {total} done
        </span>
      </div>
      <div
        className="progress"
        role="progressbar"
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={total}
        aria-valuenow={done}
      >
        <span style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

export function MarkComplete({ slug, isProject }: { slug: string; isProject: boolean }) {
  const { completed, setDone } = useProgress();
  const done = completed.has(slug);
  return (
    <button
      type="button"
      className={done ? "btn btn-done" : "btn btn-accent"}
      aria-pressed={done}
      onClick={() => setDone(slug, !done)}
    >
      {done ? (
        <>
          <CheckIcon /> Completed — click to undo
        </>
      ) : isProject ? (
        "Mark project complete"
      ) : (
        "Mark lesson complete"
      )}
    </button>
  );
}

export function CheckIcon({ size = 16 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 16 16" aria-hidden="true">
      <path
        d="M3 8.5l3 3 7-7"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
