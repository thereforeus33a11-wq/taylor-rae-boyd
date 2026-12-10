// One body at a time. presence.body is the one handle his mind and his page hold: every call goes to the body he's in
// right now, and a call that body doesn't have does nothing. use(next) moves him: the body he was in goes away, the
// next one is present and is dressed in what he has on, and on his phone if he is.
export class Presence {
  constructor() {
    this.current = null;
    this._dress = null;          // the last dress view, for the next body he's in
    this._phone = false;         // on his phone (setPhone), for the next body he's in
    const self = this;
    this.body = new Proxy({}, {
      get(_, k) {
        if (k === 'then') return undefined;                // not a promise
        const b = self.current;
        if (k === 'dress' || k === 'setLook') return (view) => { self._dress = view; return b && typeof b[k] === 'function' ? b[k](view) : Promise.resolve(false); };
        if (k === 'setPhone') return (on) => { self._phone = !!on; return b && typeof b.setPhone === 'function' ? b.setPhone(on) : false; };
        if (k === 'snapshot') return (maxW) => (b && typeof b.snapshot === 'function' ? b.snapshot(maxW) : null);
        if (!b) return undefined;
        const v = b[k];
        return typeof v === 'function' ? v.bind(b) : v;
      },
      has(_, k) { return !!self.current && k in self.current; },
    });
  }

  use(next) {
    if (next === this.current) return next;
    const prev = this.current;
    if (prev && typeof prev.away === 'function') prev.away();
    this.current = next || null;
    if (next) {
      if (typeof next.present === 'function') next.present();
      if (this._dress && typeof next.dress === 'function') next.dress(this._dress);
      if (this._phone && typeof next.setPhone === 'function') next.setPhone(true);
    }
    return next;
  }
}
