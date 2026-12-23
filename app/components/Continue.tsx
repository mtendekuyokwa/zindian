import { Link } from "react-router";

import { lessonUrl } from "~/lib/curriculum";
import { useNextLesson } from "~/lib/nextLesson";

// The home page's way back in: the first lesson you haven't finished, plus a
// progress bar for the whole course.
export function ContinueLesson() {
  const { total, done, next, pct } = useNextLesson();

  const label =
    done === 0
      ? "Start with lesson one"
      : next
        ? "Continue lesson"
        : "Review the course";

  return (
    <div className="continue">
      <div className="hero-actions">
        <Link
          className="btn btn-primary"
          to={next ? lessonUrl(next.lesson.slug) : "/paths"}
        >
          {label}
        </Link>
        <Link className="btn btn-ghost" to="/paths">
          See all paths
        </Link>
      </div>

      <div className="continue-progress">
        <div
          className="progress"
          role="progressbar"
          aria-label="Course progress"
          aria-valuemin={0}
          aria-valuemax={total}
          aria-valuenow={done}
        >
          <span style={{ width: `${pct}%` }} />
        </div>
        <p>
          {done} of {total} lessons done
          {next ? (
            <>
              {" · "}Next: {next.lesson.title}
            </>
          ) : (
            " · You've finished every published lesson."
          )}
        </p>
      </div>
    </div>
  );
}
