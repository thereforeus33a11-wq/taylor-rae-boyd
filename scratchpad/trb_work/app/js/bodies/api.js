// What any body of his answers to. He has one body at a time (js/bodies/presence.js); the 2D body
// (js/bodies/body2d.js) is the first, and a later one implements the same calls. His mind, his look and the page only
// ever use these. Every call is safe on a body that is away; a body that can't do one does nothing and says so in
// features().
//
// expression and attention (from his mind)
//   setExpression(face, strength)   one of the faces in js/mind.js FACES, strength 0.3..1 (feel)
//   gaze(where)                      at | away | down | up | left | right (look)
//   setState({ valence, emotion })   how he sits right now; the body's idle movement follows it
//   setWall(on, { reason })          the held smile, chin down, still (his wall)
//   setThinking(on) · setListening(on) · setAsleep(on) · setTired(on) · phrase(text)
//   beat(kind)                       a body-only moment: sigh | stretch | glance | hum | hands | lookUp
//   setPhone(on)                     on his phone: head tipped, eyes down toward the card; beats run over it
// the voice
//   mouth({ amt, vis, level })       what his voice is doing this frame (null: quiet); the next update() draws it
// what he has on
//   dress(view)                      js/look.js view(): { state, art, hold }; resolves when what's drawn changed
//   art()                            what this body can draw of his things (rig.json "layers" as loaded), or null
//   snapshot(maxW)                   a small PNG data URL of him as drawn now, in what he has on (the Closet's
//                                    preview), or null when there's nothing to read
// self-view
//   mirror(face)                     his honest look at himself: { text, ... }
//   features()                       [{ id, label }] what this body can do (MIRROR DUTY reads it)
// being here
//   present() · away()               this body is the one he's in, or not (one at a time)
//   update(dt, { face }) · draw(dt)  every frame while present (update's own mouth, when given, wins over mouth())
//   on(kind, fn)                     'ready' | 'lost' | 'dressed' | 'art' (what it can draw of his things changed)
export const BODY_CALLS = ['setExpression', 'gaze', 'setState', 'setWall', 'setThinking', 'setListening', 'setAsleep', 'setTired',
  'phrase', 'beat', 'mouth', 'dress', 'art', 'mirror', 'features', 'present', 'away', 'update', 'draw', 'on', 'setPhone', 'snapshot'];

// the calls a body is missing (an empty list: it can be his body)
export function missingCalls(body) {
  return BODY_CALLS.filter(k => !body || typeof body[k] !== 'function');
}
