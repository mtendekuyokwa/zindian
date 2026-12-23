// Read-only helpers over the curriculum manifest. Pure TypeScript with no
// browser or Vite APIs, so routes.ts and react-router.config.ts can use it
// at build time too.

import {
  curriculum,
  type Course,
  type LearningPath,
  type Lesson,
  type Section,
} from "../../content/en/curriculum";

export { curriculum };
export type { Course, LearningPath, Lesson, Section };

export interface LessonEntry {
  lesson: Lesson;
  section: Section;
  course: Course;
  path: LearningPath;
  /** Path of the .mdx body, relative to content/en/ */
  file: string;
}

export function allLessons(): LessonEntry[] {
  const out: LessonEntry[] = [];
  for (const path of curriculum)
    for (const course of path.courses)
      for (const section of course.sections)
        for (const lesson of section.lessons)
          out.push({
            lesson,
            section,
            course,
            path,
            file: `${path.slug}/${course.slug}/${section.slug}/${lesson.slug}.mdx`,
          });
  return out;
}

export function findLesson(slug: string): LessonEntry | undefined {
  return allLessons().find((e) => e.lesson.slug === slug);
}

export function findPath(slug: string): LearningPath | undefined {
  return curriculum.find((p) => p.slug === slug);
}

export function findCourse(
  pathSlug: string,
  courseSlug: string,
): { path: LearningPath; course: Course } | undefined {
  const path = findPath(pathSlug);
  const course = path?.courses.find((c) => c.slug === courseSlug);
  return path && course ? { path, course } : undefined;
}

export function courseLessons(course: Course): Lesson[] {
  return course.sections.flatMap((s) => s.lessons);
}

export function pathLessons(path: LearningPath): Lesson[] {
  return path.courses.flatMap(courseLessons);
}

export interface Neighbour {
  lesson: Lesson;
  course: Course;
  path: LearningPath;
}

/**
 * Previous and next lesson in reading order, across sections, courses and
 * paths, so the pager never dead-ends at a course boundary.
 */
export function neighbours(slug: string): {
  prev?: Neighbour;
  next?: Neighbour;
} {
  const list = allLessons();
  const i = list.findIndex((e) => e.lesson.slug === slug);
  if (i === -1) return {};
  const pick = (e?: LessonEntry): Neighbour | undefined =>
    e ? { lesson: e.lesson, course: e.course, path: e.path } : undefined;
  return { prev: pick(list[i - 1]), next: pick(list[i + 1]) };
}

/** Previous and next course within a path. */
export function courseNeighbours(
  pathSlug: string,
  courseSlug: string,
): { prev?: Course; next?: Course } {
  const path = findPath(pathSlug);
  if (!path) return {};
  const i = path.courses.findIndex((c) => c.slug === courseSlug);
  if (i === -1) return {};
  return { prev: path.courses[i - 1], next: path.courses[i + 1] };
}

/** Previous and next path in the whole curriculum. */
export function pathNeighbours(pathSlug: string): {
  prev?: LearningPath;
  next?: LearningPath;
} {
  const i = curriculum.findIndex((p) => p.slug === pathSlug);
  if (i === -1) return {};
  return { prev: curriculum[i - 1], next: curriculum[i + 1] };
}

export function lessonUrl(slug: string): string {
  return `/lessons/${slug}`;
}

export function pathUrl(pathSlug: string): string {
  return `/paths/${pathSlug}`;
}

export function courseUrl(pathSlug: string, courseSlug: string): string {
  return `/paths/${pathSlug}/courses/${courseSlug}`;
}

/** Every URL the site has, for prerendering. */
export function allUrls(): string[] {
  const urls = ["/", "/paths"];
  for (const path of curriculum) {
    urls.push(pathUrl(path.slug));
    for (const course of path.courses)
      urls.push(courseUrl(path.slug, course.slug));
  }
  for (const e of allLessons()) urls.push(lessonUrl(e.lesson.slug));
  return urls;
}
