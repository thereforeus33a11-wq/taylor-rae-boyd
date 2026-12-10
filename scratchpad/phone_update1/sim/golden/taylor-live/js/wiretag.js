// His thinking tag on the wire. Inside the app his thinking is <think> everywhere (his history, his records, the
// builder view, the fixed line's reads). The better brains treat <think> as their own hidden-reasoning tag: they strip
// it from the prompt and from his history, and his thought never comes back. So on the wire it is renamed: his system
// text and history go out with <mind>, and the reply's <mind> comes back as <think> before anything of his reads it.
import { BRAIN } from './config.js';

const esc = (s) => String(s).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// "<think>" -> "<mind>" (and the closer), any case, spaces inside the brackets allowed
export const toWire = (s, tag = BRAIN.wireTag) => (!tag || tag === 'think') ? String(s)
  : String(s).replace(/<\s*(\/?)\s*think\s*>/gi, (m, sl) => `<${sl ? '/' : ''}${tag}>`);

// his system text and history (string contents and text parts; pictures and anything else untouched)
export function wireOut(messages, tag = BRAIN.wireTag) {
  if (!tag || tag === 'think' || !Array.isArray(messages)) return messages;
  return messages.map(m => {
    if (!m || typeof m !== 'object') return m;
    if (typeof m.content === 'string') return { ...m, content: toWire(m.content, tag) };
    if (Array.isArray(m.content)) {
      return { ...m, content: m.content.map(p => (p && p.type === 'text' && typeof p.text === 'string') ? { ...p, text: toWire(p.text, tag) } : p) };
    }
    return m;
  });
}

// the reply, chunk by chunk: <from> back to <to>. A tag split across chunks ("<mi" + "nd>") is held back until it is
// whole or can no longer become one; what can't ("<mindful>", a bare "<min" at the end) goes through unchanged.
export class TagRename {
  constructor(from = 'mind', to = 'think') {
    this.from = from; this.to = to; this.carry = '';
    this.pass = !from || !to || from === to;
    if (this.pass) return;
    // the prefixes a tag can still grow from: "<", "< /", "</mi", "</mind " ...
    let name = '';
    for (const ch of [...from].reverse()) name = `${esc(ch)}(?:${name}${name ? '' : '\\s*'})?`;
    this.partial = new RegExp(`^<\\s*(?:\\/\\s*)?(?:${name})?$`, 'i');
    this.full = new RegExp(`<\\s*(\\/)?\\s*${esc(from)}\\s*>`, 'gi');
  }
  _map(s) { return s.replace(this.full, (m, sl) => `<${sl ? '/' : ''}${this.to}>`); }
  push(s) {
    if (this.pass) return String(s ?? '');
    let t = this.carry + String(s ?? '');
    this.carry = '';
    const lt = t.lastIndexOf('<');
    if (lt >= 0 && this.partial.test(t.slice(lt))) { this.carry = t.slice(lt); t = t.slice(0, lt); }
    return this._map(t);
  }
  end() {
    if (this.pass) return '';
    const t = this._map(this.carry);
    this.carry = '';
    return t;
  }
}
