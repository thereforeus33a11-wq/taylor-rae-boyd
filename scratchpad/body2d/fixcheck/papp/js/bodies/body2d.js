// His 2D body behind the body calls (js/bodies/api.js): the rig (js/rig.js: one mesh, one weight map, his layered
// picture and face plates) and the motion over it (js/body.js). The names his mind already uses (feel, look, ...) are
// passed through as they are.
import { BODY_CALLS } from './api.js';

export class Body2D {
  constructor({ rig, body }) {
    this.kind = '2d';
    this.rig = rig;
    this.body = body;
    this.here = true;
    this._mouth = null;
  }

  setExpression(face, strength) { return this.body.feel(face, strength); }
  gaze(where, secs) { return this.body.look(where, secs); }
  setState(s) { return this.body.setState(s); }
  setWall(on, o) { return this.body.setWall(on, o); }
  setThinking(v) { return this.body.setThinking(v); }
  setListening(v) { return this.body.setListening(v); }
  setAsleep(v) { return this.body.setAsleep(v); }
  setTired(v) { return this.body.setTired(v); }
  phrase(t) { return this.body.phrase(t); }
  beat(kind) { return this.here ? this.body.beat(kind) : false; }
  mouth(m) { this._mouth = m || null; }
  dress(view) { return this.body.setLook(view); }
  art() { return this.rig.art ? this.rig.art() : null; }
  mirror(face) { return this.here ? this.body.mirror(face) : null; }
  features() { return this.here ? this.body.features() : []; }
  present() { this.here = true; if (this.rig.cv) this.rig.cv.hidden = false; }
  away() { this.here = false; if (this.rig.cv) this.rig.cv.hidden = true; }
  update(dt, o = {}) { if (this.here) this.body.update(dt, { ...o, mouth: o && o.mouth !== undefined ? o.mouth : this._mouth }); }
  draw(dt) { if (this.here) this.rig.draw(dt); }
  on(kind, fn) { return this.rig.on ? this.rig.on(kind, fn) : () => {}; }

  // the names js/mind.js and js/main.js call on a body today
  feel(face, strength) { return this.setExpression(face, strength); }
  look(where, secs) { return this.gaze(where, secs); }
  setLook(view) { return this.dress(view); }
  nod(d) { return this.body.nod(d); }
  snap(p) { return this.body.snap(p); }
  bindTouch(c) { return this.body.bindTouch(c); }
  get drawn() { return this.body.drawn; }
  get speaking() { return this.body.speaking; }
}

export const BODY2D_CALLS = BODY_CALLS;
