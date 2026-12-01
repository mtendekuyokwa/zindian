import { useEffect, useRef, useState } from "react";

// Each knowledge-check question links up to the part of the lesson that
// answers it. After that jump, this pill offers a one-click way back to
// the question, so revising never means hunting for your place.

export function BackToQuestions() {
  const [visible, setVisible] = useState(false);
  const from = useRef<HTMLAnchorElement | null>(null);

  useEffect(() => {
    const section = document.querySelector(".sec-knowledge-check");
    if (!section) return;

    const onClick = (e: Event) => {
      const link = (e.target as Element | null)?.closest?.("a.jump-link");
      if (!link || !section.contains(link)) return;
      from.current = link as HTMLAnchorElement;
      setVisible(true);
    };
    section.addEventListener("click", onClick);

    // Hide the pill once the questions are back on screen, however the
    // learner got there.
    const observer = new IntersectionObserver((entries) => {
      if (entries.some((en) => en.isIntersecting)) setVisible(false);
    });
    // Observe the heading rather than the whole section, so the pill
    // doesn't vanish while any sliver of the list is still visible.
    const target = section.querySelector("h2") ?? section;
    // Delay observing until after the jump, or the first report
    // ("visible", from before the jump) would hide the pill at once.
    let started = false;
    const start = () => {
      if (!started) {
        started = true;
        observer.observe(target);
      }
    };
    window.addEventListener("scroll", start, { once: true, passive: true });

    return () => {
      section.removeEventListener("click", onClick);
      window.removeEventListener("scroll", start);
      observer.disconnect();
    };
  }, []);

  if (!visible) return null;

  return (
    <button
      type="button"
      className="back-to-questions"
      onClick={() => {
        const link = from.current;
        setVisible(false);
        if (!link) return;
        link.closest("li")?.scrollIntoView({ block: "center" });
        link.focus({ preventScroll: true });
      }}
    >
      <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
        <path d="M6 1.5v9M2 6.5l4 4 4-4" fill="none" stroke="currentColor" strokeWidth="1.6" />
      </svg>
      Back to the knowledge check
    </button>
  );
}
