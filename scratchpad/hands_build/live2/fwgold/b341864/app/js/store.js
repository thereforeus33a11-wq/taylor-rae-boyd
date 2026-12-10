// His memory of your conversations, kept on this phone (data/memory.json through serve.py). What he knows about
// people (names, facts, their people, how he stands with them) is in data/people.json (js/people.js).
// Saved a couple of seconds after changes. His own records (memory log, notes, tastes, project) live in
// self.json / autobiography.jsonl / project.jsonl through js/self.js Records, not here.
import { kidScrub } from './kidguard.js';

export function freshMemory() {
  return {
    version: 3,
    created: Date.now(),
    life: null,                         // Life state (js/life.js), persisted here
    gossip: [],                         // { who, what, at, told }
    history: [],                        // recent exchanges as chat messages; their lines carry who (a people record id)
    summaries: [],                      // older conversation, condensed in his own words: { who, at, text }
    stats: { turns: 0, firstMet: null, lastHeard: null },
  };
}
// (version 3: what he knows about people lives in data/people.json, js/people.js; serve.py moved a v2 file's them and
// people there once, at start-up)

const LIMITS = { gossip: 30, history: 40, summaries: 20 };

// keep only the v3 shape (anything else an old file carries stays out); a v2 summary string is the owner's; a v1 file
// (the earlier persona's) gives up nothing
function fromSaved(d) {
  const m = freshMemory();
  if (!d || typeof d !== 'object') return m;
  if (d.version === 2 || d.version === 3) {
    if (Number.isFinite(d.created)) m.created = d.created;
    if (d.stats && typeof d.stats === 'object') m.stats = { ...m.stats, ...d.stats };
    if (d.life && typeof d.life === 'object') m.life = d.life;
    if (Array.isArray(d.gossip)) m.gossip = d.gossip;
    if (Array.isArray(d.history)) m.history = d.history.filter(x => x && (x.role === 'user' || x.role === 'assistant') && typeof x.content === 'string');
    if (Array.isArray(d.summaries)) m.summaries = d.summaries.map(x => typeof x === 'string' ? { who: 'owner', at: null, text: x }
      : x && typeof x === 'object' && typeof x.text === 'string' ? { who: typeof x.who === 'string' ? x.who : 'owner', at: x.at || null, text: x.text } : null).filter(Boolean);
  }
  return m;
}

export class Store {
  constructor({ fetch = null, base = '' } = {}) {
    const f = fetch || ((u, o) => globalThis.fetch(u, o));
    this._fetch = (u, o) => f(u, o);
    this.base = base;
    this.data = freshMemory(); this._t = null; this.ok = false; this.fromV1 = false;
  }

  // v3 loads as is (a v2 file's history, summaries and stats too); a v1 file (the server has not migrated it yet)
  // gives up nothing: none of it was his
  async load() {
    try {
      const r = await this._fetch(this.base + '/api/memory');
      const d = await r.json();
      if (d && typeof d === 'object' && Object.keys(d).length) {
        this.fromV1 = d.version !== 2 && d.version !== 3;
        this.data = fromSaved(d);
      }
      this.ok = true;
    } catch (e) {
      console.warn('memory not loaded (is serve.py running?)', e);
    }
    return this.data;
  }

  trim() {
    const d = this.data;
    d.gossip = d.gossip.slice(-LIMITS.gossip);
    d.history = d.history.slice(-LIMITS.history * 2);   // condensing keeps it near LIMITS.history; this is a backstop
    d.summaries = d.summaries.slice(-LIMITS.summaries);
  }

  save(now = false) {
    clearTimeout(this._t);
    const go = () => {
      this.trim();
      this._fetch(this.base + '/api/memory', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(this.data) })
        // the server's second gate for the fixed line dropped something of it: drop the same here, so nothing sends it
        .then(r => (r && r.ok && r.json ? r.json() : null)).then(j => { if (j && j.kid) kidScrub(this.data); })
        .catch(e => console.warn('memory not saved', e));
    };
    if (now) go(); else { this._t = setTimeout(go, 2000); if (this._t && this._t.unref) this._t.unref(); }
  }

  // the owner cleared it (the owner's forget did the server side); this drops the copy in the page
  reset() {
    clearTimeout(this._t); this._t = null;
    const life = this.data.life;
    this.data = freshMemory();
    this.data.life = life;
  }

  // an append-only log of what he does on this phone (data/diary.jsonl): the builder view reads it
  log(kind, payload) {
    this._fetch(this.base + '/api/diary', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ at: new Date().toISOString(), ...payload, kind }) }).catch(() => {});   // the kind always wins
  }

  addUnique(list, text, max = 200) {
    const t = String(text).trim().slice(0, max);
    if (!t) return false;
    const low = t.toLowerCase();
    if (list.some(x => (typeof x === 'string' ? x : x.text || x.line || '').toLowerCase() === low)) return false;
    list.push(t);
    return true;
  }
}

export { LIMITS };
