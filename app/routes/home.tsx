import { Link } from "react-router";

import type { Route } from "./+types/home";
import { Journey } from "~/components/Journey";
import { lessonUrl } from "~/lib/curriculum";
import { site } from "~/site.config";

export function meta({}: Route.MetaArgs) {
  return [
    { title: `${site.courseName} | ${site.name}` },
    { name: "description", content: site.tagline },
  ];
}

const steps = [
  {
    title: "Read the lesson",
    body: "Each lesson opens with what it covers and why it matters, often with a diagram you can play with.",
  },
  {
    title: "Do the assignment",
    body: "The best free articles, videos and exercises on the topic, in the order to work through them.",
  },
  {
    title: "Check yourself",
    body: "A short list of questions. If you can't answer one, it links straight back to the part that explains it.",
  },
  {
    title: "Build a project",
    body: "Every three or four lessons you build something on your own, in a Google Colab notebook.",
  },
];

export default function Home() {
  return (
    <div className="wrap">
      <section className="hero">
        <p className="mono-label">{site.name} chapter</p>
        <h1>From your first line of Python to your first Zindi competition.</h1>
        <p className="lede">
          A free, self-paced machine learning course. No experience needed, and
          everything runs in your browser on Google Colab, so all you need is
          an internet connection.
        </p>
        <div className="hero-actions">
          <Link className="btn btn-primary" to={lessonUrl("how-this-course-works")}>
            Start with lesson one
          </Link>
          <Link className="btn btn-ghost" to="/paths">
            See all paths
          </Link>
        </div>
      </section>

      <section aria-labelledby="map-heading" className="home-section">
        <h2 id="map-heading" className="section-title">
          The whole course
        </h2>
        <p className="section-lede">
          Three paths, taken in order. Each one is a run of courses, and each
          course is a line of lessons with a project every few stops.
        </p>
        <Journey />
      </section>

      <section aria-labelledby="how-heading" className="home-section">
        <h2 id="how-heading" className="section-title">
          How each lesson works
        </h2>
        <ol className="steps">
          {steps.map((s, i) => (
            <li key={s.title} className={i === steps.length - 1 ? "is-project" : ""}>
              <span className="step-n" aria-hidden="true">
                {i + 1}
              </span>
              <h3>{s.title}</h3>
              <p>{s.body}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="home-section cta-band">
        <div>
          <h2>Not sure where to begin?</h2>
          <p>
            Start with the Introduction section. It takes about an evening and
            explains everything else.
          </p>
        </div>
        <Link className="btn btn-accent" to={lessonUrl("how-this-course-works")}>
          Read “How this course works”
        </Link>
      </section>
    </div>
  );
}
