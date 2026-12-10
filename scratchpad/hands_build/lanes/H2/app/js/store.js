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

// (A1) one mind at a time: the lease this host holds. Every request store, records, people and mind make carries it
// (X-Taylor-Mind, X-Taylor-Host) next to the build and identity headers; the page's and the runner's fetch wrappers
// read it from here. suspended: this host was told another mind holds him (the `lease` answer, review M7), so its fenced
// writers stay quiet until it holds the lease again.
export const MIND = { epoch: null, host: 'page', suspended: false };
export function mindHeaders() {
  const h = { 'X-Taylor-Host': MIND.host };
  if (MIND.epoch != null) h['X-Taylor-Mind'] = String(MIND.epoch);
  return h;
}
// the paths the house fences by epoch (serve.py FENCED plus the alive/ routes)
export const FENCED_PATHS = ['/api/chat', '/api/memory', '/api/self', '/api/autobiography', '/api/diary', '/api/events',
  '/api/people', '/api/appearance', '/api/glance', '/api/fetch', '/api/notify', '/api/hand', '/api/speak-closed', '/api/inbox/ack',
  '/api/phone/clip'];
// (hands slice 1) his hands' routes are fenced by prefix, matched by path segment (/api/stylex is not under /api/style);
// Stop his screen and the owner's own routes work from any tab. serve.py and the e2e harness carry the same two lists
export const FENCED_PREFIXES = ['/api/screen', '/api/style', '/api/addons', '/api/phoneset', '/api/meter'];
export const FENCE_EXEMPT = ['/api/screen/close', '/api/style/owner', '/api/addons/owner', '/api/phoneset/owner'];
export function isFenced(url) {
  const p = String(url || '').replace(/^https?:\/\/[^/]+/, '').split('?')[0];
  if (FENCED_PATHS.includes(p)) return true;
  return !FENCE_EXEMPT.includes(p) && FENCED_PREFIXES.some(x => p === x || p.startsWith(x + '/'));
}
// a fence answer: { error: 'lease', lease: true } (never `stale`, which is the stale-tab answer)
export function isLeaseAnswer(status, body) {
  return (status === 409 || status === 423) && !!body && body.lease === true;
}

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
    this.rev = null;
  }

  // (A1) the lease this host holds: { epoch, host }. A new epoch lifts the suspension of the fenced writers
  setMind({ epoch = null, host = MIND.host } = {}) {
    MIND.epoch = epoch; MIND.host = host === 'runner' ? 'runner' : 'page';
    MIND.suspended = epoch == null;
  }
  suspend() { MIND.suspended = true; clearTimeout(this._t); this._t = null; }

  // v3 loads as is (a v2 file's history, summaries and stats too); a v1 file (the server has not migrated it yet)
  // gives up nothing: none of it was his
  async load() {
    try {
      const r = await this._fetch(this.base + '/api/memory');
      const rv = r && r.headers && r.headers.get ? r.headers.get('X-Taylor-Rev') : null;
      this.rev = rv != null && /^\d+$/.test(rv) ? Number(rv) : null;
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

  // save(true) answers when the house has the write (the hidden-release order waits for it, review M7)
  save(now = false) {
    clearTimeout(this._t);
    if (MIND.suspended) return Promise.resolve(null);
    const go = () => {
      if (MIND.suspended) return Promise.resolve(null);   // another mind holds him: no write from here
      this.trim();
      const headers = { 'Content-Type': 'application/json' };
      if (this.rev != null) headers['X-Taylor-Base-Rev'] = String(this.rev);
      return this._fetch(this.base + '/api/memory', { method: 'POST', headers, body: JSON.stringify(this.data) })
        .then(async r => {
          const j = r && r.json ? await r.json().catch(() => null) : null;
          if (r && r.status === 409 && j && j.lease) { this.suspend(); return j; }
          if (r && r.status === 409 && j && Number.isFinite(j.rev)) {
            // (A1) the memory rev: somebody else wrote over the copy this one was built on. The house's copy wins
            this.log('memory_conflict', { rev: j.rev, had: this.rev });
            await this.load();
            return j;
          }
          if (j && Number.isFinite(j.rev)) this.rev = j.rev;
          // the server's second gate for the fixed line dropped something of it: drop the same here, so nothing sends it
          if (j && j.kid) kidScrub(this.data);
          return j;
        })
        .catch(e => { console.warn('memory not saved', e); return null; });
    };
    if (now) return go();
    this._t = setTimeout(go, 2000); if (this._t && this._t.unref) this._t.unref();
    return Promise.resolve(null);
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
