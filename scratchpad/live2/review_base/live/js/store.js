// Her memory, kept on this phone (data/memory.json through serve.py). Saved a couple of seconds after changes.

export function freshMemory() {
  return {
    version: 1,
    created: Date.now(),
    life: null,                 // Life state (needs, activity, temperature, sleep)
    them: { name: null, facts: [] },   // what she knows about the person on the phone
    people: {},                 // other people she knows about: { name: [facts] }
    me: { like: [], hate: [], want: [], interest: [], habit: [] },  // who she's becoming, in her own words
    gossip: [],                 // { who, what, at, told: false }
    notebook: [],               // { at, line }  her delivery notebook
    thoughts: [],               // her last private thoughts { at, text }
    history: [],                // recent exchanges as chat messages
    summaries: [],              // older conversation, condensed in her words
    stats: { turns: 0, firstMet: null, lastHeard: null },
  };
}

const LIMITS = { facts: 60, people: 30, me: 25, gossip: 30, notebook: 60, thoughts: 40, history: 40, summaries: 20 };

export class Store {
  constructor() { this.data = freshMemory(); this._t = null; this.ok = false; }

  async load() {
    try {
      const r = await fetch('/api/memory');
      const d = await r.json();
      if (d && d.version) this.data = Object.assign(freshMemory(), d);
      this.ok = true;
    } catch (e) {
      console.warn('memory not loaded (is serve.py running?)', e);
    }
    return this.data;
  }

  trim() {
    const d = this.data;
    d.them.facts = d.them.facts.slice(-LIMITS.facts);
    for (const k of Object.keys(d.me)) d.me[k] = d.me[k].slice(-LIMITS.me);
    const names = Object.keys(d.people);
    if (names.length > LIMITS.people) for (const n of names.slice(0, names.length - LIMITS.people)) delete d.people[n];
    d.gossip = d.gossip.slice(-LIMITS.gossip);
    d.notebook = d.notebook.slice(-LIMITS.notebook);
    d.thoughts = d.thoughts.slice(-LIMITS.thoughts);
    d.summaries = d.summaries.slice(-LIMITS.summaries);
  }

  save(now = false) {
    clearTimeout(this._t);
    const go = () => {
      this.trim();
      fetch('/api/memory', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(this.data) })
        .catch(e => console.warn('memory not saved', e));
    };
    if (now) go(); else this._t = setTimeout(go, 2000);
  }

  // an append-only log of her inner life and actions on this phone (data/diary.jsonl)
  log(kind, payload) {
    fetch('/api/diary', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ at: new Date().toISOString(), kind, ...payload }) }).catch(() => {});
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
