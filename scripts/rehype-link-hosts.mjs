// When several links in a row go to the same website ("variables, data
// types, operators and casting" all on w3schools.com), only the last one
// needs to show the site's name. This marks the others with
// data-host-repeat so app/components/mdx.tsx can leave their label out.

function hostOf(href) {
  try {
    return new URL(href).hostname.replace(/^www\./, "");
  } catch {
    return "";
  }
}

function visit(node) {
  if (!node.children) return;
  const links = node.children.filter(
    (c) => c.type === "element" && c.tagName === "a" && /^https?:/.test(String(c.properties?.href ?? "")),
  );
  for (let i = 0; i < links.length - 1; i++) {
    if (hostOf(String(links[i].properties.href)) === hostOf(String(links[i + 1].properties.href))) {
      links[i].properties.dataHostRepeat = "";
    }
  }
  node.children.forEach(visit);
}

export default function rehypeLinkHosts() {
  return (tree) => visit(tree);
}
