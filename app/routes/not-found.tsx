import { Link } from "react-router";

import { site } from "~/site.config";

export function meta() {
  return [{ title: `Page not found | ${site.name}` }];
}

export function NotFound() {
  return (
    <div className="wrap">
      <header className="page-head">
        <h1>Page not found</h1>
        <p className="lede">
          That page doesn't exist. It may have been renamed when the course was
          updated.
        </p>
        <p style={{ marginTop: 24 }}>
          <Link className="btn btn-primary" to="/paths">
            See all paths
          </Link>
        </p>
      </header>
    </div>
  );
}

export default NotFound;
