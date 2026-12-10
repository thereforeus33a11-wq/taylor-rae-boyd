// His memory of the person and of your conversation, kept on this phone (data/memory.json through serve.py).
// Saved a couple of seconds after changes. His own records (memory log, notes, tastes, project) live in
// self.json / autobiography.jsonl / project.jsonl through js/self.js Records, not here.
import { kidScrub } from './kidguard.js';

export function freshMemory() {
  return {
    version: 2,
    created: Date.now(),
    life: null,                         // Life state (js/life.js), persisted here
    them: { name: null, facts: [] },    // what he knows about the person on the phone
    people: {},                         // other people in their life: { name: [facts] }
    gossip: [],                         // { who, what, at, told }
    history: [],                        // recent exchanges as chat messages
    summaries: [],                      // older conversation, condensed in his own words
    stats: { turns: 0, firstMet: null, lastHeard: null },
  };
}

const LIMITS = { facts: 60, people: 30, gossip: 30, history: 40, summaries: 20 };

// keep only the v2 shape (anything else an old file carries stays out)
function fromSaved(d) {
  const m = freshMemory();
  if (!d || typeof d !== 'object') return m;
  if (Number.isFinite(d.created)) m.created = d.created;
  if (d.them && typeof d.them === 'object') {
    m.them.name = typeof d.them.name === 'string' ? d.them.name : null;
    m.them.facts = Array.isArray(d.them.facts) ? d.them.facts.filter(f => typeof f === 'string') : [];
  }
  if (d.people && typeof d.people === 'object') {
    // (serve.py's migration drops the archived persona's own people before a v1 file ever reaches the page)
    for (const [n, f] of Object.entries(d.people)) if (Array.isArray(f)) m.people[n] = f.filter(x => typeof x === 'string');
  }
  if (d.stats && typeof d.stats === 'object') m.stats = { ...m.stats, ...d.stats };
  if (d.version === 2) {
    if (d.life && typeof d.life === 'object') m.life = d.life;
    if (Array.isArray(d.gossip)) m.gossip = d.gossip;
    if (Array.isArray(d.history)) m.history = d.history.filter(x => x && (x.role === 'user' || x.role === 'assistant') && typeof x.content === 'string');
    if (Array.isArray(d.summaries)) m.summaries = d.summaries.filter(x => typeof x === 'string');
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

  // v2 loads as is; a v1 file (the server has not migrated it yet) gives up only them, people and stats
  async load() {
    try {
      const r = await this._fetch(this.base + '/api/memory');
      const d = await r.json();
      if (d && typeof d === 'object' && Object.keys(d).length) {
        this.fromV1 = d.version !== 2;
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
    d.them.facts = d.them.facts.slice(-LIMITS.facts);
    const names = Object.keys(d.people);
    if (names.length > LIMITS.people) for (const n of names.slice(0, names.length - LIMITS.people)) delete d.people[n];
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
