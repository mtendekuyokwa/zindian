# Contributing lessons

Thank you for helping. Most of the course is now written, but every lesson can
be improved and new sections can still be proposed.

## The short version

1. Pick a lesson that needs work, or propose a new section in
   `content/en/curriculum.ts`.
2. Add your lessons to its `lessons: []` list (slug, title, one-sentence
   description, `type: "lesson"` or `"project"`).
3. Create `content/en/<path>/<course>/<section>/<slug>.mdx` for each, starting
   from a template below.
4. Run `npm run build`. It fails with a clear message if a file is missing, a
   slug is reused, or a knowledge-check link points at a heading that doesn't exist.
5. Open a pull request.

## Rules of thumb

- **3–4 lessons, then a project.** Every section ends with one.
- **Point to great material; don't rewrite it.** Our text introduces and explains.
  The assignment links to the best free articles, videos and exercises.
- **Write your own words.** Don't copy text from other courses, including The
  Odin Project (its text is CC BY-NC-SA licensed). Link to it instead.
- **Check every link opens** and is free to use. Prefer pages that work on a phone
  and don't need an account.
- **No video embeds.** Use `<Watch>` (a link card). Embeds cost megabytes on
  mobile data before anyone presses play.
- **British spelling, plain English, short sentences.** Many learners read in a
  second language.
- **Projects have no solutions.** Give requirements, hidden hints that nudge,
  and a checklist. Include one or two checkable numbers (e.g. "176 rows kept") so
  learners know they're on track.
- **Test every code example** and every notebook exercise before submitting.

## Lesson template

````mdx
import { Assignment, Note } from "~/components/lesson";

## Introduction

What this lesson is about and why it matters, in 2–3 short paragraphs.

## Lesson overview

In this lesson you'll learn:

- Something the learner will be able to do.
- Another thing.

## A heading for your explanation

Your explanation. Add as many sections as you need.

```python
print("Code examples must actually run.")
```

<Note title="Optional callout" variant="tip">
  Variants are "note" (default), "tip" and "critical".
</Note>

## Assignment

<Assignment>
  1. Read [this article](https://example.com) and try every example.
  2. Complete the [practice notebook](#notebook) for this lesson.
</Assignment>

## Knowledge check

Use these to check what you've taken in. If you can't answer one, click it to jump back to the part that covers it.

- [A question answered in that section?](#a-heading-for-your-explanation)

## Additional resources

Optional extras if you want to go further.

- [Something deeper](https://example.com)
````

Knowledge-check links use the heading text in lowercase with spaces as hyphens
and punctuation removed: `## When you're stuck` → `#when-youre-stuck`. The
build checks them.

How links behave, so you don't have to do anything special:

- **Every knowledge-check question must be a link** to the section that
  answers it. Questions show as numbered cards; after a learner jumps up, a
  "Back to the knowledge check" button takes them back to that question.
- **Links to other sites** open in a new tab with an arrow. In the assignment
  and additional resources, the site's name is shown too (`kaggle.com`). When
  several links in a row go to the same site, only the last one shows it.
- **`#notebook`** jumps to the notebook download box at the top of the lesson.
- **Images** go in `public/images/` and are referenced as `/images/name.png`. Keep them small (people study on mobile data), and give every image `alt` text describing what it shows. The build fails if an image is missing or has no alt text.
- **Links to other lessons** (`/lessons/control-flow#decisions-inside-loops`)
  load instantly without a page reload, and the build checks those anchors too.

## Project template

```mdx
import { Assignment, Hint, Note, Revisit } from "~/components/lesson";

## Introduction

What they'll build and why.

## Before you start

Anything they need to know or download.

## Assignment

<Assignment>
  Open the [starter notebook](#notebook) and complete each requirement in its own cell.

  1. **Requirement one.** Details.
     <Revisit>[Lesson section it needs](/lessons/some-lesson#some-heading)</Revisit>
  2. **Requirement two.** Details.
     <Revisit>[Another section](/lessons/other-lesson#other-heading)</Revisit>

  #### Extra credit

  - Something optional and harder.
</Assignment>

## Hints

<Hint title="Requirement 1: a question a stuck learner would ask">
  A nudge, not the answer.
</Hint>

## Checklist

You've finished this project when:

- Restart session and run all works with no errors.
- A checkable result, e.g. "Requirement 1 reports 176 rows".
```

## Components you can use in lessons

| Component | Import from | Use |
| --- | --- | --- |
| `Note` | `~/components/lesson` | Callout box. `variant`: `note`, `tip`, `critical`. |
| `Assignment` | `~/components/lesson` | The assignment panel. |
| `Hint` | `~/components/lesson` | Collapsed hint for projects. |
| `Revisit` | `~/components/lesson` | Under a project requirement: links to the lesson sections it needs. |
| `Watch` | `~/components/lesson` | Video link card: `href`, `title`, `by`, `length`. |
| Diagrams | `~/components/viz/*` | Interactive visualisations. Add new ones here. |

## Notebooks

Notebooks are generated, not hand-edited. Each section has a module,
`scripts/nb_<section>.py` (for example `nb_files_and_libraries.py`), with
one function per notebook and a `build()` that `scripts/build_notebooks.py`
calls. The helpers (`md`, `code`, `write`, `write_data`) are in
`scripts/nbkit.py`. Run `npm run notebooks`, then set
`notebook: "<file>.ipynb"` on the lesson in `curriculum.ts`.

- Add check cells (`assert ...`) so learners get instant feedback.
- Before publishing, run every notebook with your own answers and make sure
  each check cell passes and each deliberately broken cell fails as intended.
- Practice data is generated with a fixed random seed. Any number quoted in a
  lesson, such as a project checklist, must come from the same cleaning rules
  the notebook states.
- Mark made-up data as made up, in both the lesson and the notebook.
- If a lesson's diagram needs the same data as its notebook, generate it from
  the notebook module (as `nb_visualising.py` writes
  `app/components/viz/farmData.ts`) rather than copying numbers by hand.
- Test with the library versions Colab actually has, not the newest ones.
  Colab publishes its installed packages in
  [googlecolab/backend-info](https://github.com/googlecolab/backend-info/blob/main/pip-freeze.txt).
  In November 2026 that was Python 3.13, NumPy 2.4.6, pandas 2.2.3,
  matplotlib 3.10.0, seaborn 0.13.2 and scikit-learn 1.6.1. scikit-learn
  results can't be worked out in plain Python, so record them in the
  section module (see `EXPECTED` in `nb_first_models.py`), or compute them
  with `scripts/sklearn_results.py`, which writes `scripts/sklearn_results.json`
  for the builder to read, and have the notebook tests confirm them. The
  builder itself must keep running without scikit-learn. The
  pandas website documents pandas 3, which prints some things differently
  (text columns show as `str`, not `object`), so copy outputs from a real
  run, not from the docs.
