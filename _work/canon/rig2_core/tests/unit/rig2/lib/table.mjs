// Where the rig2 tests find things: the build root, his limits table, and the articulation spec it was made from.
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../..');
export const TABLE_PATH = path.join(ROOT, 'js/rig2/limits.json');
export const loadTable = () => JSON.parse(readFileSync(TABLE_PATH, 'utf8'));

// the spec sits beside this build tree (scratchpad/rig2/); RIG2_SPEC names it when the tree moves
export const SPEC_PATH = process.env.RIG2_SPEC || path.resolve(ROOT, '../rig2/ARTICULATION_SPEC.md');
export const specText = () => (existsSync(SPEC_PATH) ? readFileSync(SPEC_PATH, 'utf8') : null);

// one section of the spec ("2.15", "4.5", "12"): from its heading to the next heading of the same or a higher level
export function section(spec, sec) {
  const lines = spec.split('\n');
  const esc = sec.replace(/\./g, '\\.');
  const start = lines.findIndex((l) => new RegExp(`^#{2,3} ${esc}[ .]`).test(l));
  if (start < 0) return null;
  const level = lines[start].match(/^#+/)[0].length;
  let end = lines.length;
  for (let i = start + 1; i < lines.length; i++) {
    const m = lines[i].match(/^(#+) /);
    if (m && m[1].length <= level) { end = i; break; }
  }
  return lines.slice(start, end);
}

// the first line of a section that holds the row text, and the numbers in it (signs dropped: rows say "40° each side")
export function row(spec, sec, text) {
  const lines = section(spec, sec);
  if (!lines) return null;
  const line = lines.find((l) => l.includes(text));
  if (!line) return null;
  const nums = (line.replace(/−/g, '-').match(/\d+(?:\.\d+)?/g) || []).map(Number);
  return { line, nums };
}
