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

/** Previous and next lesson within the same course. */
export function neighbours(slug: string): {
  prev?: Lesson;
  next?: Lesson;
} {
  const entry = findLesson(slug);
  if (!entry) return {};
  const list = courseLessons(entry.course);
  const i = list.findIndex((l) => l.slug === slug);
  return { prev: list[i - 1], next: list[i + 1] };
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
