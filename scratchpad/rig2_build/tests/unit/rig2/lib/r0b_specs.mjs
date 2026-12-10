// Where the R0b tests read their sources: the three specs the body-life rows cite, by the `doc` named in each source
// note. The specs sit beside this build tree (scratchpad/rig2/ and scratchpad/rig2/life/); RIG2_SPEC_DIR names the
// folder that holds ARTICULATION_SPEC.md when the tree moves. Unlike lib/table.mjs, a section here may be a level-4
// heading too (AGING_SPEC's 15.5.5), and a row may be any line of the section that holds the text.
import { readFileSync, existsSync } from 'node:fs';
import path from 'node:path';
import { ROOT } from './table.mjs';

const DIR = process.env.RIG2_SPEC_DIR || path.resolve(ROOT, '../rig2');
export const DOCS = {
  ARTICULATION_SPEC: path.join(DIR, 'ARTICULATION_SPEC.md'),
  BODY_LIFE_SPEC: path.join(DIR, 'life/BODY_LIFE_SPEC.md'),
  AGING_SPEC: path.join(DIR, 'AGING_SPEC.md'),
};
const cache = new Map();
export function docText(doc) {
  if (!cache.has(doc)) { const p = DOCS[doc]; cache.set(doc, p && existsSync(p) ? readFileSync(p, 'utf8') : null); }
  return cache.get(doc);
}
export const haveDocs = () => Object.keys(DOCS).every((d) => docText(d) !== null);

// the lines of one numbered section, from its heading to the next heading of the same or a higher level
export function sectionOf(doc, sec) {
  const text = docText(doc);
  if (!text) return null;
  const lines = text.split('\n');
  const esc = sec.replace(/\./g, '\\.');
  const start = lines.findIndex((l) => new RegExp(`^#{2,4} ${esc}[ .]`).test(l));
  if (start < 0) return null;
  const level = lines[start].match(/^#+/)[0].length;
  let end = lines.length;
  for (let i = start + 1; i < lines.length; i++) { const m = lines[i].match(/^(#+) /); if (m && m[1].length <= level) { end = i; break; } }
  return lines.slice(start, end);
}

// the first line of the section holding the text, and its numbers (signs dropped, as lib/table.mjs does)
export function rowOf(doc, sec, text) {
  const lines = sectionOf(doc, sec);
  if (!lines) return null;
  const line = lines.find((l) => l.includes(text));
  if (!line) return null;
  const nums = (line.replace(/−/g, '-').match(/\d+(?:\.\d+)?/g) || []).map(Number);
  return { line, nums };
}
