import type { Route } from "./+types/home";
import { ContinueLesson } from "~/components/Continue";
import {
  Arrow,
  Bulb,
  Chart,
  Question,
  Spark,
  Spiral,
  Squiggle,
  Star,
  Trophy,
} from "~/components/Doodles";
import { Journey } from "~/components/Journey";
import { PersonItem } from "~/components/People";
import { curriculum, pathLessons } from "~/lib/curriculum";
import {
  contributors,
  reviewers,
  site,
  sponsors,
  sponsorUrl,
} from "~/site.config";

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
    Icon: Bulb,
  },
  {
    title: "Do the assignment",
    body: "The best free articles, videos and exercises on the topic, in the order to work through them.",
    Icon: Chart,
  },
  {
    title: "Check yourself",
    body: "A short list of questions. If you can't answer one, it links straight back to the part that explains it.",
    Icon: Question,
  },
  {
    title: "Build a project",
    body: "Every three or four lessons you build something on your own, in a Google Colab notebook.",
    Icon: Trophy,
  },
];

export default function Home() {
  const courses = curriculum.flatMap((path) => path.courses);
  const lessons = curriculum.flatMap(pathLessons);

  return (
    <div className="landing">
      <div className="landing-shapes" aria-hidden="true">
        <img src="/brand/block-three.png" alt="" className="side-shape side-shape-hero" />
        <img src="/brand/block-two.png" alt="" className="side-shape side-shape-a" />
        <img src="/brand/block-one.png" alt="" className="side-shape side-shape-b" />
        <img src="/brand/block-three.png" alt="" className="side-shape side-shape-c" />
      </div>
      <div className="wrap">
      <section className="hero">
        <div className="hero-copy">
          <p className="mono-label">
            <Spark className="doodle-inline" />
            {site.name} chapter
          </p>
          <h1>From your first line of Python to your first Zindi competition.</h1>
          <p className="lede">
            A free, self-paced machine learning course. No experience needed,
            and everything runs in your browser on Google Colab, so all you need
            is an internet connection.
          </p>
          <ContinueLesson />
        </div>

        <aside className="hero-card">
          <p className="mono-label">The course in numbers</p>
          <dl className="hero-stats">
            <div>
              <dt>Paths</dt>
              <dd>{curriculum.length}</dd>
            </div>
            <div>
              <dt>Courses</dt>
              <dd>{courses.length}</dd>
            </div>
            <div>
              <dt>Lessons &amp; projects</dt>
              <dd>{lessons.length}</dd>
            </div>
          </dl>
          <Squiggle className="hero-card-squiggle" />
        </aside>

        <div className="hero-doodles" aria-hidden="true">
          <Spark className="doodle d1" />
          <Spiral className="doodle d2" />
          <Arrow className="doodle d3" />
          <Star className="doodle d4" />
        </div>
      </section>

      <div className="doodle-strip" aria-hidden="true" />

      <section aria-labelledby="map-heading" className="home-section">
        <h2 id="map-heading" className="section-title">
          The whole course
          <Star className="title-doodle" />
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
          {steps.map((step, i) => (
            <li key={step.title} className={i === steps.length - 1 ? "is-project" : ""}>
              <span className="step-n" aria-hidden="true">
                {String(i + 1).padStart(2, "0")}
              </span>
              <step.Icon className="step-doodle" />
              <h3>{step.title}</h3>
              <p>{step.body}</p>
            </li>
          ))}
        </ol>
      </section>

      <section aria-labelledby="thanks-heading" className="home-section thanks">
        <div className="doodle-texture" aria-hidden="true" />
        <h2 id="thanks-heading" className="section-title">
          Thanks
        </h2>
        <p className="section-lede">
          This course stays free because people give their time and support to
          it.
        </p>

        <div className="thanks-grid">
          <div className="thanks-panel">
            <p className="mono-label">Sponsored by</p>
            <ul className="people-list">
              {sponsors.map((person) => (
                <PersonItem key={person.name} person={person} />
              ))}
            </ul>
            <a
              className="btn btn-ghost thanks-add"
              href={sponsorUrl}
              target="_blank"
              rel="noreferrer"
            >
              Become a sponsor
            </a>
          </div>

          <div className="thanks-panel">
            <p className="mono-label">Course reviewers</p>
            <ul className="people-list">
              {reviewers.map((person) => (
                <PersonItem key={person.name} person={person} />
              ))}
            </ul>
          </div>

          <div className="thanks-panel">
            <p className="mono-label">Contributors</p>
            <ul className="people-list">
              {contributors.map((person) => (
                <PersonItem key={person.name} person={person} />
              ))}
            </ul>
          </div>
        </div>
      </section>
      </div>
    </div>
  );
}
