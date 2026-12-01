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
  githubRepo: "",
  githubBranch: "main",

  zindiUrl: "https://zindi.world",
} as const;

export function colabUrl(notebookFile: string): string | null {
  if (!site.githubRepo) return null;
  return `https://colab.research.google.com/github/${site.githubRepo}/blob/${site.githubBranch}/public/notebooks/${notebookFile}`;
}

export function notebookDownloadUrl(notebookFile: string): string {
  return `/notebooks/${notebookFile}`;
}
