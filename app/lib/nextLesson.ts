import { allLessons } from "./curriculum";
import { useProgress } from "./progress";

// Where the learner is up to, shared by the home page and the header.
// Progress is per browser, so the first render (server) sees nothing done.
export function useNextLesson() {
  const { completed } = useProgress();
  const lessons = allLessons();
  const total = lessons.length;
  const done = lessons.filter((e) => completed.has(e.lesson.slug)).length;
  const next = lessons.find((e) => !completed.has(e.lesson.slug));
  const pct = total === 0 ? 0 : Math.round((done / total) * 100);
  return { total, done, next, pct };
}
