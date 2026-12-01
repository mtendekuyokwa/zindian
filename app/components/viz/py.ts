/**
 * A string written the way Python prints it inside a list or dictionary:
 * single quotes, unless the text contains a single quote and no double one.
 * pyRepr('"Lilongwe') -> '"Lilongwe'   (JSON.stringify would give "\"Lilongwe")
 */
export function pyRepr(s: string): string {
  if (s.includes("'") && !s.includes('"')) return `"${s}"`;
  return `'${s.replace(/\\/g, "\\\\").replace(/'/g, "\\'")}'`;
}
