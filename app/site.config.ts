// Everything chapter-specific lives here, so it can be changed in one place.

export const site = {
  name: "Zindi Malawi",
  courseName: "Getting Started in ML",
  tagline:
    "A free, self-paced path from your first line of Python to your first Zindi competition.",

  // Where learners go when they are stuck. Replace with the chapter's real
  // WhatsApp group, Discord server or similar. While `url` is empty the
  // "Ask the chapter" box points people to Zindi's discussion boards instead.
  help: {
    label: "the Zindi Malawi chapter group",
    url: "",
  },

  // "owner/repo" of the public GitHub repository that hosts this site.
  // When set, every notebook also gets an "Open in Colab" link that loads it
  // straight from GitHub. Until then learners download the notebook and
  // upload it to Colab themselves, which always works.
  githubRepo: "mtendekuyokwa/zindian",
  githubBranch: "main",

  zindiUrl: "https://zindi.world",
} as const;

// People thanked on the home page. `avatar` is an image in public/people;
// without one the site draws the person's initials instead.
export interface Person {
  name: string;
  role?: string;
  url?: string;
  avatar?: string;
}

export const sponsors: Person[] = [
  { name: "Prince Jimu", role: "MUBAS" },
  { name: "Uchizi Kanyimbo", role: "MUBAS" },
];

export const reviewers: Person[] = [
  { name: "Fatu Kromah", role: "Zindi Liberia" },
  { name: "Eric Jagwara", role: "Zindi Uganda" },
];

export const contributors: Person[] = [
  {
    name: "Mtende Kuyokwa",
    url: "https://github.com/mtendekuyokwa",
    avatar: "/people/mtende-kuyokwa.jpg",
  },
  {
    name: "Pemphero",
    url: "https://github.com/Phero49",
    avatar: "/people/pemphero.png",
  },
];

// Where the "Become a sponsor" button points.
export const sponsorUrl = "https://ubale.app/mtendekuyokwa";

export function colabUrl(notebookFile: string): string | null {
  if (!site.githubRepo) return null;
  return `https://colab.research.google.com/github/${site.githubRepo}/blob/${site.githubBranch}/public/notebooks/${notebookFile}`;
}

export function notebookDownloadUrl(notebookFile: string): string {
  return `/notebooks/${notebookFile}`;
}
