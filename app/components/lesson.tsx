// Building blocks used inside lesson .mdx files. Import what you need at the
// top of a lesson, e.g.  import { Note, Assignment } from "~/components/lesson";

import type { ReactNode } from "react";

export function Note({
  title,
  variant = "note",
  children,
}: {
  title?: string;
  variant?: "note" | "tip" | "critical";
  children: ReactNode;
}) {
  return (
    <aside className={`note note-${variant}`}>
      {title && <p className="note-title">{title}</p>}
      {children}
    </aside>
  );
}

/** The work to do for a lesson: readings, videos and exercises. */
export function Assignment({ children }: { children: ReactNode }) {
  return <div className="assignment">{children}</div>;
}

/** A collapsed hint. Learners open it only if they need it. */
export function Hint({ title, children }: { title: string; children: ReactNode }) {
  return (
    <details className="hint">
      <summary>{title}</summary>
      <div>{children}</div>
    </details>
  );
}

/**
 * A video as a link, not an embed: embedded players cost several megabytes
 * before anyone presses play, which matters on mobile data.
 */
export function Watch({
  href,
  title,
  by,
  length,
  children,
}: {
  href: string;
  title: string;
  by: string;
  length?: string;
  children?: ReactNode;
}) {
  return (
    <a className="watch" href={href} target="_blank" rel="noreferrer">
      <span className="watch-icon" aria-hidden="true">
        <svg width="16" height="16" viewBox="0 0 16 16">
          <path d="M5 3.5v9l7.5-4.5z" fill="currentColor" />
        </svg>
      </span>
      <span>
        <span className="watch-title">{title}</span>
        <span className="watch-meta">
          {by}
          {length ? `, ${length}` : ""} (video, opens in a new tab)
        </span>
        {children && <span className="watch-why">{children}</span>}
      </span>
    </a>
  );
}

/**
 * Inside a project requirement: where the skill it needs was taught.
 * Usage: <Revisit>[Dictionaries](/lessons/lists-dicts-functions#dictionaries)</Revisit>
 */
export function Revisit({ children }: { children: ReactNode }) {
  return (
    <span className="revisit">
      <span className="revisit-label">Revisit</span> {children}
    </span>
  );
}
