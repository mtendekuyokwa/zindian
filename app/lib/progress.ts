import { useCallback, useMemo, useSyncExternalStore } from "react";

// Completed lessons are kept in this browser only (no accounts yet).
// Storage can be unavailable (private windows, blocked site data), so every
// access is guarded and we fall back to memory for the current visit.

const KEY = "zindi-malawi-ml:completed:v1";
const EMPTY = "[]";

let memory = EMPTY;
const listeners = new Set<() => void>();

function readRaw(): string {
  try {
    return window.localStorage.getItem(KEY) ?? memory;
  } catch {
    return memory;
  }
}

function writeRaw(value: string) {
  memory = value;
  try {
    window.localStorage.setItem(KEY, value);
  } catch {
    // Storage blocked: progress lasts for this visit only.
  }
  listeners.forEach((l) => l());
}

function parse(raw: string): string[] {
  try {
    const value: unknown = JSON.parse(raw);
    return Array.isArray(value)
      ? value.filter((v): v is string => typeof v === "string")
      : [];
  } catch {
    return [];
  }
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  const onStorage = (e: StorageEvent) => {
    if (e.key === KEY) listener();
  };
  window.addEventListener("storage", onStorage);
  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", onStorage);
  };
}

export function useProgress() {
  // The server (and the first client render) always sees "nothing done",
  // then React swaps in the stored value right after hydration.
  const raw = useSyncExternalStore(subscribe, readRaw, () => EMPTY);
  const completed = useMemo(() => new Set(parse(raw)), [raw]);

  const setDone = useCallback((slug: string, done: boolean) => {
    const next = new Set(parse(readRaw()));
    if (done) next.add(slug);
    else next.delete(slug);
    writeRaw(JSON.stringify([...next]));
  }, []);

  const countDone = useCallback(
    (slugs: string[]) => slugs.filter((s) => completed.has(s)).length,
    [completed],
  );

  return { completed, setDone, countDone };
}
