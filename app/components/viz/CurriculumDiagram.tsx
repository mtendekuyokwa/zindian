import { useState } from "react";

import { curriculum } from "~/lib/curriculum";

// "How this course works": the five levels of the curriculum, drawn as nested
// frames using the real Foundations path. Pick a level to highlight it.

type Level = "path" | "course" | "section" | "lesson" | "project";

const levels: { id: Level; label: string; text: string }[] = [
  {
    id: "path",
    label: "Path",
    text: "A path is a big goal, like “get comfortable with Python and data”. There are three paths, and you take them in order.",
  },
  {
    id: "course",
    label: "Course",
    text: "A course is one subject inside a path. Foundations has four, starting with Getting Started and Python Basics.",
  },
  {
    id: "section",
    label: "Section",
    text: "A section groups three or four lessons that build on each other, and always ends with a project.",
  },
  {
    id: "lesson",
    label: "Lesson",
    text: "A lesson is one sitting: a short introduction from us, then an assignment of articles, videos or exercises. Plan on one to three hours.",
  },
  {
    id: "project",
    label: "Project",
    text: "A project is where you build something on your own, using everything from the section. Expect to get stuck. That is the point.",
  },
];

export function CurriculumDiagram() {
  const [level, setLevel] = useState<Level>("section");
  const path = curriculum[0];
  const course = path.courses.find((c) => c.slug === "python") ?? path.courses[0];
  const section = course.sections[0];
  const current = levels.find((l) => l.id === level)!;

  const on = (id: Level) => (level === id ? " is-on" : "");

  return (
    <figure className="viz wide cdiag">
      <p className="viz-title">How the course is organised</p>
      <div className="seg" role="group" aria-label="Choose a level">
        {levels.map((l) => (
          <button
            key={l.id}
            type="button"
            aria-pressed={level === l.id}
            onClick={() => setLevel(l.id)}
          >
            {l.label}
          </button>
        ))}
      </div>

      <div className={`cdiag-frame cdiag-path${on("path")}`}>
        <span className="cdiag-tag">Path: {path.title}</span>
        <div className="cdiag-courses">
          {path.courses.map((c) =>
            c.slug === course.slug ? (
              <div key={c.slug} className={`cdiag-frame cdiag-course${on("course")}`}>
                <span className="cdiag-tag">Course: {c.title}</span>
                <div className="cdiag-sections">
                  {c.sections.map((s) =>
                    s.slug === section.slug ? (
                      <div key={s.slug} className={`cdiag-frame cdiag-section${on("section")}`}>
                        <span className="cdiag-tag">Section: {s.title}</span>
                        <ol className="cdiag-stops">
                          {s.lessons.map((l) => {
                            const isProject = l.type === "project";
                            const lit = isProject ? on("project") : on("lesson");
                            return (
                              <li
                                key={l.slug}
                                className={`cdiag-stop${isProject ? " is-project" : ""}${lit}`}
                                title={l.title}
                              >
                                <span className="cdiag-dot" aria-hidden="true" />
                                <span className="cdiag-stop-label">{l.title}</span>
                              </li>
                            );
                          })}
                        </ol>
                      </div>
                    ) : (
                      <div key={s.slug} className="cdiag-chip">
                        Section: {s.title}
                      </div>
                    ),
                  )}
                </div>
              </div>
            ) : (
              <div key={c.slug} className="cdiag-chip">
                {c.title}
              </div>
            ),
          )}
        </div>
      </div>

      <figcaption className="viz-caption" aria-live="polite">
        <strong>{current.label}.</strong> {current.text}
      </figcaption>
    </figure>
  );
}
