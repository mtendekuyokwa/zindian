import {
  isRouteErrorResponse,
  Link,
  Links,
  Meta,
  NavLink,
  Outlet,
  Scripts,
  ScrollRestoration,
} from "react-router";

import type { Route } from "./+types/root";
import "./app.css";
import { site } from "./site.config";

export const links: Route.LinksFunction = () => [
  { rel: "preconnect", href: "https://api.fontshare.com" },
  { rel: "preconnect", href: "https://cdn.fontshare.com", crossOrigin: "anonymous" },
  { rel: "preconnect", href: "https://fonts.googleapis.com" },
  { rel: "preconnect", href: "https://fonts.gstatic.com", crossOrigin: "anonymous" },
  {
    rel: "stylesheet",
    href: "https://api.fontshare.com/v2/css?f[]=clash-grotesk@600&f[]=general-sans@400,500,600&display=swap",
  },
  {
    rel: "stylesheet",
    href: "https://fonts.googleapis.com/css2?family=Fragment+Mono&display=swap",
  },
];

export function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-GB">
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="theme-color" content="#fcf9f3" media="(prefers-color-scheme: light)" />
        <meta name="theme-color" content="#1c1913" media="(prefers-color-scheme: dark)" />
        <Meta />
        <Links />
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
  return (
    <header className="site-header">
      <div className="wrap">
        <Link to="/" className="brand">
          <span className="brand-mark" aria-hidden="true">
            Z
          </span>
          <span>
            {site.name} <small>{site.courseName}</small>
          </span>
        </Link>
        <nav className="nav" aria-label="Main">
          <NavLink to="/paths">Paths</NavLink>
          <NavLink to="/lessons/how-this-course-works">Start here</NavLink>
        </nav>
      </div>
    </header>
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
