// Wraps each "## Heading" of a lesson and everything under it (up to the
// next "##") in <section class="lesson-sec sec-<heading id>">.
//
// That lets the stylesheet treat standard sections differently, for
// example .sec-knowledge-check and .sec-additional-resources, without
// lesson authors having to add wrapper components. Run it after
// rehype-slug so the headings already have their ids.

export default function rehypeSections() {
  return (tree) => {
    const out = [];
    let current = null;
    for (const node of tree.children) {
      const isH2 = node.type === "element" && node.tagName === "h2";
      if (isH2) {
        const id = String(node.properties?.id ?? "");
        current = {
          type: "element",
          tagName: "section",
          properties: { className: ["lesson-sec", id ? `sec-${id}` : ""].filter(Boolean) },
          children: [node],
        };
        out.push(current);
      } else if (current && node.type !== "mdxjsEsm") {
        current.children.push(node);
      } else {
        out.push(node);
      }
    }
    tree.children = out;
  };
}
