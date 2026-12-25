import { useState } from "react";
import {
  isRouteErrorResponse,
  Link,
  Links,
  Meta,
  NavLink,
  Outlet,
  Scripts,
  ScrollRestoration,
  useLocation,
  useRouteLoaderData,
} from "react-router";

import type { Route } from "./+types/root";
import "./app.css";
import { lessonUrl } from "./lib/curriculum";
import { useNextLesson } from "./lib/nextLesson";
import { ThemeToggle } from "./components/ThemeToggle";
import { site } from "./site.config";

export const links: Route.LinksFunction = () => [
  { rel: "icon", href: "/favicon.svg", type: "image/svg+xml" },
  { rel: "icon", href: "/favicon-32.png", type: "image/png", sizes: "32x32" },
  { rel: "apple-touch-icon", href: "/apple-touch-icon.png" },
  { rel: "preconnect", href: "https://fonts.googleapis.com" },
  { rel: "preconnect", href: "https://fonts.gstatic.com", crossOrigin: "anonymous" },
  {
    rel: "stylesheet",
    href: "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap",
  },
];

// The star count is fetched once at build time (every page is prerendered)
// and cached, so the static site never calls the GitHub API from a browser.
let starsCache: number | null | undefined;

async function fetchStars(): Promise<number | null> {
  if (starsCache !== undefined) return starsCache;
  if (!site.githubRepo) return (starsCache = null);
  try {
    const res = await fetch(`https://api.github.com/repos/${site.githubRepo}`, {
      headers: {
        Accept: "application/vnd.github+json",
        "User-Agent": "zindian-site",
      },
    });
    if (!res.ok) throw new Error(`GitHub returned ${res.status}`);
    const repo = (await res.json()) as { stargazers_count?: unknown };
    starsCache =
      typeof repo.stargazers_count === "number" ? repo.stargazers_count : null;
  } catch {
    // Offline build or rate limit: keep the link, drop the number.
    starsCache = null;
  }
  return starsCache;
}

export async function loader() {
  return { stars: await fetchStars() };
}

export function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-GB">
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)" />
        <meta name="theme-color" content="#141414" media="(prefers-color-scheme: dark)" />
        <Meta />
        <Links />
        <script
          dangerouslySetInnerHTML={{
            __html: `(function(){try{var t=localStorage.getItem('theme');if(t==='dark'||t==='light'){document.documentElement.dataset.theme=t;document.documentElement.style.colorScheme=t;}}catch(e){}})();`,
          }}
        />
      </head>
      <body>
        <a className="skip-link" href="#main">
          Skip to content
        </a>
        <SiteHeader />
        <main id="main">{children}</main>
        <SiteFooter />
        <ScrollRestoration />
        <Scripts />
      </body>
    </html>
  );
}

function SiteHeader() {
  const data = useRouteLoaderData<typeof loader>("root");
  const { done, next } = useNextLesson();
  const location = useLocation();
  const [menuOpen, setMenuOpen] = useState(false);
  const repoUrl = site.githubRepo ? `https://github.com/${site.githubRepo}` : null;

  const resumeUrl = next ? lessonUrl(next.lesson.slug) : "/paths";
  const resumeLabel = done > 0 ? "Continue" : "Start here";

  const feedbackUrl = site.githubRepo
    ? `https://github.com/${site.githubRepo}/issues/new?${new URLSearchParams({
        labels: "feedback",
        title: "Feedback",
        body: `Page: ${location.pathname}\n\nWhat happened:\n\nWhat I expected:\n`,
      }).toString()}`
    : null;

  const closeMenu = () => setMenuOpen(false);

  return (
    <header className="site-header">
      <div className="wrap">
        <Link to="/" className="brand" onClick={closeMenu}>
          <MalawiMark />
          <span>
            {site.name} <small>{site.courseName}</small>
          </span>
        </Link>
        <div className="header-actions">
          <ThemeToggle />
          <button
            type="button"
            className="menu-toggle"
            aria-label={menuOpen ? "Close menu" : "Open menu"}
            aria-expanded={menuOpen}
            aria-controls="site-nav"
            onClick={() => setMenuOpen((v) => !v)}
          >
            <MenuIcon open={menuOpen} />
          </button>
        </div>
        <nav id="site-nav" className={`nav${menuOpen ? " is-open" : ""}`} aria-label="Main">
          <NavLink to="/paths" onClick={closeMenu}>Paths</NavLink>
          <Link to={resumeUrl} onClick={closeMenu}>{resumeLabel}</Link>
          {repoUrl && (
            <a
              className="nav-github"
              href={repoUrl}
              target="_blank"
              rel="noreferrer"
              aria-label={`Star ${site.githubRepo} on GitHub${
                data?.stars != null ? ` (${data.stars} stars)` : ""
              }`}
              onClick={closeMenu}
            >
              <GitHubMark />
              <span className="nav-github-label">Star us</span>
              <span className="nav-github-count" aria-hidden="true">
                <StarMark />
                {data?.stars != null && <span>{data.stars}</span>}
              </span>
            </a>
          )}
          {feedbackUrl && (
            <a
              className="nav-feedback"
              href={feedbackUrl}
              target="_blank"
              rel="noreferrer"
              aria-label="Give feedback on GitHub"
              onClick={closeMenu}
            >
              <FeedbackMark />
              <span className="nav-feedback-label">Feedback</span>
            </a>
          )}
        </nav>
      </div>
    </header>
  );
}

function MenuIcon({ open }: { open: boolean }) {
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" aria-hidden="true">
      {open ? (
        <>
          <path d="M6 6l12 12" />
          <path d="M18 6 6 18" />
        </>
      ) : (
        <>
          <path d="M4 7h16" />
          <path d="M4 12h16" />
          <path d="M4 17h16" />
        </>
      )}
    </svg>
  );
}

// A hand-drawn Malawi flag: black, red and green bands with a rising sun.
function MalawiMark() {
  return (
    <svg
      className="brand-flag"
      viewBox="0 0 36 26"
      width="34"
      height="24"
      aria-hidden="true"
    >
      <path
        d="M3 2.6C13 2.1 24 2.4 33 2.8c.6 6.6.5 13.8.1 20.4C23 23.8 12 23.6 3.2 23.1 2.5 16.3 2.6 9 3 2.6Z"
        fill="#339e35"
      />
      <path
        d="M3.1 9.2C13 8.8 24 8.9 33 9.4l.1 7.6C23 17.5 12 17.4 3 17 2.9 14.4 2.9 11.7 3.1 9.2Z"
        fill="#ce1126"
      />
      <path
        d="M3 2.6C13 2.1 24 2.4 33 2.8l.1 6.6C23 8.9 12 8.8 3.1 9.2 2.8 7 2.8 4.8 3 2.6Z"
        fill="#111"
      />
      <path
        d="M3 2.6C13 2.1 24 2.4 33 2.8c.6 6.6.5 13.8.1 20.4C23 23.8 12 23.6 3.2 23.1 2.5 16.3 2.6 9 3 2.6Z"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
      />
      <path d="M13.4 9.2a4.6 4.6 0 0 1 9.2 0Z" fill="#ce1126" />
      <g stroke="#ce1126" strokeWidth="1" strokeLinecap="round">
        <path d="M18 1.8v1.4M13 3.2l.7 1M23 3.2l-.7 1M10.6 6.4h1.4M25.4 6.4h-1.4" />
      </g>
    </svg>
  );
}

function GitHubMark() {
  return (
    <svg viewBox="0 0 16 16" width="17" height="17" fill="currentColor" aria-hidden="true">
      <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z" />
    </svg>
  );
}

function StarMark() {
  return (
    <svg viewBox="0 0 16 16" width="13" height="13" fill="currentColor" aria-hidden="true">
      <path d="M8 1.5l1.94 3.93 4.34.63-3.14 3.06.74 4.32L8 11.4l-3.88 2.04.74-4.32L1.72 6.06l4.34-.63L8 1.5Z" />
    </svg>
  );
}

function FeedbackMark() {
  return (
    <svg
      viewBox="0 0 16 16"
      width="15"
      height="15"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M2 3.2h12v8H7.5L4 14v-2.8H2z" />
      <path d="M5 6h6M5 8.4h3.5" />
    </svg>
  );
}

function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="wrap">
        <p>
          {site.courseName}, by the {site.name} chapter. Free to use and share.
        </p>
        <p>
          Structure inspired by{" "}
          <a href="https://www.theodinproject.com/">The Odin Project</a>.
          Competitions on <a href={site.zindiUrl}>Zindi</a>.
        </p>
      </div>
    </footer>
  );
}

export default function App() {
  return <Outlet />;
}

export function ErrorBoundary({ error }: Route.ErrorBoundaryProps) {
  let title = "Something went wrong";
  let details = "Reload the page. If it keeps happening, tell the chapter.";
  let stack: string | undefined;

  if (isRouteErrorResponse(error)) {
    if (error.status === 404) {
      title = "Page not found";
      details = "That page doesn't exist. It may have moved.";
    } else {
      details = error.statusText || details;
    }
  } else if (import.meta.env.DEV && error instanceof Error) {
    details = error.message;
    stack = error.stack;
  }

  return (
    <div className="wrap" style={{ paddingTop: 64 }}>
      <h1 style={{ fontSize: 40 }}>{title}</h1>
      <p style={{ marginTop: 12, color: "var(--ink-2)" }}>{details}</p>
      <p style={{ marginTop: 24 }}>
        <Link className="btn btn-primary" to="/paths">
          See all paths
        </Link>
      </p>
      {stack && (
        <pre style={{ marginTop: 24, overflowX: "auto", fontSize: 13 }}>
          <code>{stack}</code>
        </pre>
      )}
    </div>
  );
}
