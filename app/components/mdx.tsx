// Replacements for plain elements inside lesson .mdx files. They're wired
// up by the <MDXProvider> in routes/lesson-layout.tsx.

import type { ComponentPropsWithoutRef, MouseEvent } from "react";
import { Link } from "react-router";

/** "https://www.kaggle.com/learn/python" -> "kaggle.com" */
export function hostOf(href: string): string {
  try {
    return new URL(href).hostname.replace(/^www\./, "");
  } catch {
    return "";
  }
}

export function ExternalIcon() {
  return (
    <svg className="ext-icon" width="10" height="10" viewBox="0 0 10 10" aria-hidden="true">
      <path d="M3 1.5h5.5V7M8.5 1.5 1.5 8.5" fill="none" stroke="currentColor" strokeWidth="1.5" />
    </svg>
  );
}

/**
 * Scrolls to an id on this page and briefly highlights it.
 *
 * A plain "#id" link would also work, but React Router treats the hash
 * change as a navigation and its scroll restoration then scrolls the page
 * back to where it was. So the jump is done here instead.
 */
export function jumpTo(e: MouseEvent<HTMLAnchorElement>, href: string) {
  if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const el = document.getElementById(decodeURIComponent(href.slice(1)));
  if (!el) return;
  e.preventDefault();
  // Update the address bar (so the link can be copied) without adding a
  // history entry or waking the router.
  history.replaceState(history.state, "", href);
  el.scrollIntoView({ block: "start" });
  // Move keyboard focus too, so the next Tab continues from here.
  if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "-1");
  el.focus({ preventScroll: true });
  el.classList.remove("is-flash");
  void el.offsetWidth; // restart the animation if it's the same target
  el.classList.add("is-flash");
  el.addEventListener("animationend", () => el.classList.remove("is-flash"), { once: true });
}

function MdxLink({
  href = "",
  children,
  "data-host-repeat": hostRepeat,
  ...rest
}: ComponentPropsWithoutRef<"a"> & { "data-host-repeat"?: string }) {
  // A file on this site, such as a practice CSV: a plain download link.
  // (The router would treat it as a page and show "not found".)
  if (href.startsWith("/") && /\.[a-z0-9]+$/i.test(href.split(/[?#]/)[0])) {
    return (
      <a href={href} download {...rest}>
        {children}
      </a>
    );
  }

  // Another page of this site: client-side navigation, no full reload.
  if (href.startsWith("/")) {
    return (
      <Link to={href} {...rest}>
        {children}
      </Link>
    );
  }

  // A jump within this lesson, e.g. a knowledge-check question.
  if (href.startsWith("#")) {
    return (
      <a href={href} className="jump-link" onClick={(e) => jumpTo(e, href)} {...rest}>
        {children}
      </a>
    );
  }

  // Somewhere else on the web: new tab, with the site's name shown so
  // learners know where they're going (and roughly how heavy it will be).
  const host = hostOf(href);
  return (
    <a href={href} target="_blank" rel="noreferrer" className="ext-link" {...rest}>
      {children}
      <span className="ext-meta">
        {host && hostRepeat === undefined && <span className="link-host">{host}</span>}
        <ExternalIcon />
        <span className="sr-only"> (opens in a new tab)</span>
      </span>
    </a>
  );
}

export const mdxComponents = { a: MdxLink };
