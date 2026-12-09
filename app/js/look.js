// What he has on, on this page: his state (js/appearance.js), kept on the server (POST /api/appearance, compare-and-set
// on rev) and followed from the stream when another page of his changes it. His `dress` action plans the change; the
// page's 1 s tick moves it on at a human pace (only while a page of his is ticking); every change is drawn by whatever
// body he has (onChange).
//   new Look({ fetch, hold, onChange, tabId })   fetch: the page's idFetch; hold(): somebody under 18 is at the phone
import { LOOK, initial, upgrade, valid, normalize, plan, start, stop, tick, drawState, dressLine, onYouText, lookKey, changesWords, holdBreak } from './appearance.js';

const newTab = () => `tab-${Date.now().toString(36)}-${Math.floor(Math.random() * 1e9).toString(36)}`;

export class Look {
  constructor({ fetch = null, hold = () => false, onChange = () => {}, tabId = newTab(), now = () => Date.now() } = {}) {
    this._fetch = fetch || ((u, o) => globalThis.fetch(u, o));
    this.hold = hold;
    this.onChange = onChange;
    this.tabId = tabId;
    this.now = now;
    this.state = null;          // null until his records are read: his usual
    this.rev = 0;
    this._base = null;          // what the server has (its last answer), as it has it: what a write is checked against
    this.log = [];
    this.art = null;            // what the body he has can draw (rig.art()); null: nothing comes off
    this._posting = null; this._again = false; this._lastPost = 0; this._entries = []; this._dirty = false;
    this._drawn = '';
  }

  // his records (GET /api/self): what he had on, and what he changed. With his body's art loaded, what that art can't
  // show is read as it is drawn (a piece whose art under it isn't there is on; the fly zipped), so his words and his
  // body agree; with no body art yet, what is kept is read as it is
  load(self) {
    const s = self && self.appearance && upgrade(self.appearance);
    let st = s && valid(s).ok ? s : initial();
    this._base = st;
    if (this.art && this.art.parts) st = normalize(st, this.art).state;
    this.state = st;
    this.rev = this.state.rev || 0;
    this.log = Array.isArray(self && self.appearanceLog) ? self.appearanceLog.slice(-300) : [];
    this._changed(true);
    return this;
  }

  setArt(art) { this.art = art || null; this._changed(true); }

  // the owner cleared his records (forget everything): what he changed is gone from the page too, an act underway ends
  // where it got to with nothing written for it, and what he has on is read again from the server (which keeps it)
  forget({ reload = true } = {}) {
    this.log = []; this._entries = []; this._again = false;
    if (this.state && this.state.doing) this.state = { ...this.state, doing: null };
    this._changed(true);
    return reload ? this.reload() : Promise.resolve(false);
  }

  // what's on file now (GET /api/self)
  async reload() {
    try {
      const r = await this._fetch('/api/self');
      if (!r || !r.ok) return false;
      const self = await r.json();
      if (!self || typeof self !== 'object') return false;
      this.load(self);
      return true;
    } catch (e) { return false; }
  }

  get doing() { return !!(this.state && this.state.doing); }
  view() {
    const hold = !!this.hold();
    return { state: this.state || initial(), art: this.art, hold, log: this.log };
  }
  draw() { const v = this.view(); return drawState(v.state, v.art, v.hold); }
  dressLine() { const v = this.view(); return dressLine(v.state, v.art, v.hold); }
  onYou() { const v = this.view(); return onYouText(v.state, { hold: v.hold, art: v.art }); }
  key() { const v = this.view(); return `${lookKey(v.state)}|${v.hold ? 1 : 0}|${v.art ? 1 : 0}`; }

  // his dress line: { stop, steps, held, blocked, unknown, ended } (ended: the act this line cut short)
  // hold: this turn's own words said somebody under 18 is here (the page's hold() covers the people on record)
  dress(line, now = this.now(), { hold = false } = {}) {
    const v = this.view();
    const p = plan(v.state, line, { art: v.art, hold: v.hold || !!hold });
    let ended = null;
    if (v.state.doing && (p.stop || p.steps.length)) {
      const r = stop(v.state, now, 'stopped');
      this.state = r.state; ended = r.entry; this._entry(r.entry);
    }
    if (p.steps.length) this.state = start(this.state || v.state, p.steps, now, this.tabId, line);
    if (ended || p.steps.length) { this._changed(); this.persist(true); }
    return { ...p, ended };
  }

  // the page's tick: { applied, ended, entry } when something moved
  tick(now = this.now()) {
    // somebody under 18 came or went: what's drawn follows
    this._changed();
    // a write that didn't get through goes again (every LOOK.persistMs)
    if (this._dirty && !this._posting && now - this._lastPost >= LOOK.persistMs) this.persist(true);
    if (!this.state || !this.state.doing) return null;
    const r = tick(this.state, now, this.tabId, { hold: !!this.hold() });
    if (!r.changed) return null;
    this.state = r.state;
    if (r.entry) this._entry(r.entry);
    if (r.applied.length || r.ended) { this._changed(); this.persist(true); }
    else if (r.mine && now - this._lastPost >= LOOK.persistMs) this.persist(true);
    return r;
  }

  // an act underway ends where it got to (he paused, fell asleep, the house paused him)
  stop(now = this.now(), why = 'stopped') {
    if (!this.state || !this.state.doing) return null;
    const r = stop(this.state, now, why);
    this.state = r.state;
    this._entry(r.entry);
    this._changed();
    this.persist(true);
    return r.entry;
  }

  // another page of his wrote (the stream's "appearance" event)
  remote(d) {
    const st = d && d.state && upgrade(d.state);
    if (!st || !(d.rev > this.rev) || !valid(st).ok) return;
    if (d.by === this.tabId) return;
    this._base = st;
    this.state = st; this.rev = d.rev;
    if (d.entry && !this.log.some(e => e.at === d.entry.at && e.end === d.entry.end)) this.log = [...this.log, d.entry].slice(-300);
    this._changed();
  }

  _entry(e) {
    if (!e) return;
    this._entries.push(e);
    this.log = [...this.log, e].slice(-300);
  }

  _changed(force = false) {
    const k = this.key();
    if (!force && k === this._drawn) return;
    this._drawn = k;
    try { this.onChange(this.view()); } catch (e) { console.warn('look', e); }
  }

  // one write at a time; what changed meanwhile goes in the next
  persist(now = false) {
    if (!this.state) return Promise.resolve(false);
    if (this._posting) { this._again = true; return this._posting; }
    if (!now && this.now() - this._lastPost < LOOK.persistMs) return Promise.resolve(false);
    // the fixed item, on this page too: somebody under 18 here (this page's own flag, which can be ahead of the server's
    // copy) and this write would take off part of his usual or change the fly: held here, the same as the house's 409
    // hold (serve.py look_post), with nothing sent; what the server has stays
    if (this.hold() && holdBreak(this._base, this.state)) {
      const cur = this._base && valid(this._base).ok ? this._base : initial();
      this.state = cur; this.rev = cur.rev || 0;
      this._entries = []; this._dirty = false; this._again = false;
      this._changed();
      return Promise.resolve(true);
    }
    const body = { rev: this.rev, state: { ...this.state, rev: this.rev }, entry: this._entries.shift() || null, by: this.tabId };
    this._lastPost = this.now();
    this._posting = (async () => {
      let ok = false;
      try {
        const r = await this._fetch('/api/appearance', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
        let data = null;
        try { data = await r.json(); } catch (e) { /* not json */ }
        if (r.ok && data && data.appearance) {
          this._base = upgrade(data.appearance);
          this.rev = data.appearance.rev;
          this.state = { ...this.state, rev: this.rev };
          ok = true; this._dirty = false;
        } else if (r.status === 409 && data && 'appearance' in data && !data.stale) {
          // another page wrote first, or what came off can't (the art, the hold): what's on file holds
          const got = data.appearance && upgrade(data.appearance);
          const cur = got && valid(got).ok ? got : initial();
          this._base = cur;
          this.state = cur; this.rev = cur.rev || 0;
          this._entries = []; this._dirty = false;
          this._changed();
          ok = true;
        } else { if (body.entry) this._entries.unshift(body.entry); this._dirty = true; }
      } catch (e) {
        if (body.entry) this._entries.unshift(body.entry);
        this._dirty = true;
      } finally {
        this._posting = null;
      }
      if (ok && (this._again || this._entries.length)) { this._again = false; await this.persist(true); }
      return ok;
    })();
    return this._posting;
  }
}

// the bracket he gets when an act ends by itself; '' when he ended it (or nothing changed and there's nothing to say)
// once per stretch somebody under 18 is at the phone, when his body has something that can come off
export const HOLD_LINE = "[Somebody under 18 is at the phone: you stay in your usual clothes while they're here.]";

export function endLine(entry) {
  if (!entry) return '';
  const w = changesWords(entry.done);
  if (entry.end === 'done') return w ? `[Done: ${w}.]` : '';
  if (entry.end === 'gap') return `[Your page went dark while you were changing${w ? `; you'd got ${w}` : ''}. You left the rest.]`;
  if (entry.end === 'hold') return `[You left the rest on${w ? ` after ${w}` : ''}: somebody under 18 is here.]`;
  return '';
}
