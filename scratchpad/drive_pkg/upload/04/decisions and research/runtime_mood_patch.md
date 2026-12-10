# Runtime mood patch for the phone app (apply later; not applied)

Applies to `taylor/live/js/` (read-only during this job; another job is editing the app). The patch does two things:

1. **Spelling normalizer (needed for correct pronunciation).** The v2 training ids (`voice_pod/phone_ids_v2.tsv`) were
   made with `normText()` before `PiperVoice.phonemize()` and `dropG()` after it (`voice_pod/phone_norm.mjs`, via
   `ids_v2.mjs`). The phone has to run the same two steps or the model gets different ids than it learned. In the
   final 3,547 lines, 567 have ids that differ with and without the normalizer. Without it, espeak-ng reads:
   - ol' as "all" (95 words)
   - hon as "hahn" (47)
   - comin' as "kahmin" (51)
   - gettin' as "geʔn"
   - ridin' as "riddin"
   - bein' as "bane"
   - takin' as "tackin"
   - evenin' as "eevenin"
   - and about 160 other words
2. **Mood selection.** It maps her `<feel>` (plus the wall, the snap and her energy) to one of the six mood speakers.
   It sends that speaker's `sid` and runtime settings with each phrase. `firm` is a one-phrase register: only the
   wall's opener (or its flat closing line when dragged back), a firm feel, or the snap word gets it; the next phrase is
   back to her normal mood (ID §7: "fully warm again, instantly"). The model also has a seventh speaker, `plain`
   (sid 6, the coverage sentences); the phone never selects it and it has no `moods` entry.

**Order:** ship the code patch and the v2 voice (`taylor.onnx` + `taylor.onnx.json` from `out/phone2/`) together,
or the patch first. The patch is safe with the old v1 voice, because it has no `moods` block and no `sid` input, so
it behaves as today apart from the normalizer. Don't ship the v2 voice without part 1.

**Without the patch,** the v2 voice still works: it speaks sunny (sid 0) with sunny's tuned settings, because
`export.sh` copies them into `inference`. The words listed in part 1 still come out wrong.

## What the v2 voice config carries (written by train.sh + mood_check.py)

```json
"num_speakers": 7,
"speaker_id_map": {"sunny": 0, "tease": 1, "bright": 2, "flare": 3, "firm": 4, "sleepy": 5, "plain": 6},
"inference": {"noise_scale": ..., "length_scale": ..., "noise_w": ...},           // = sunny's tuned settings
"moods": {"sunny": {"sid": 0, "noise_scale": ..., "length_scale": 1.0, "noise_w": ...}, "tease": {...}, ...}
                                                        // six runtime moods only; no "plain"
```

If training ran with `MOODS=0` (single speaker), `speaker_id_map` is empty and the model has no `sid` input. Then
`moods` carries per-mood `noise_scale` / `length_scale` / `noise_w` only, and the same code still applies them.

## 1. New file: `live/js/phone_norm.js`

Copy `taylor/voice_pod/phone_norm.mjs` to `taylor/live/js/phone_norm.js` byte for byte. Use `.js`, so the
local server serves it with a JavaScript MIME type to the module worker. From then on the two copies must stay
identical. Better: change `ids_v2.mjs` line 8 to
`import { normText, dropG } from '/home/user/kyoko-agent/taylor/live/js/phone_norm.js';` and delete the voice_pod
copy. Any change to `normText`, `dropG` or `PiperVoice.phonemize` means remaking `phone_ids_v2.tsv` (and retraining),
because ids must match.

## 2. `live/js/piper.js`

```diff
@@ top of file
+import { normText, dropG } from './phone_norm.js';
+
 const CLAUSE = /([.!?,:;]+|…)/;
@@ constructor
     this.noiseW = inf.noise_w ?? 0.8;
+    // v2 mood voice: one speaker per mood (sid), each with its own tuned settings (runtime_mood_patch.md)
+    this.moods = config.moods || {};
+    this.spk = config.speaker_id_map || {};
+    this.hasSid = session.inputNames.includes('sid');
   }
@@ synth
-  async synth(text, speed = 1) {
+  async synth(text, speed = 1, mood = 'sunny') {
     const { ort } = this;
+    const md = this.moods[mood] || this.moods.sunny || {};
+    const noise = md.noise_scale ?? this.noise, length = md.length_scale ?? this.length, noiseW = md.noise_w ?? this.noiseW;
+    const sid = Number.isInteger(md.sid) ? md.sid : (this.spk[mood] ?? 0);
     const chunks = [];
-    for (const s of this.phonemize(text)) {
+    // her spellings -> what espeak should hear, then her dropped g: exactly as ids_v2.mjs made the training ids
+    for (const s of dropG(this.phonemize(normText(text)))) {
       const ids = this.ids(s);
       const feeds = {
         input: new ort.Tensor('int64', BigInt64Array.from(ids.map(BigInt)), [1, ids.length]),
         input_lengths: new ort.Tensor('int64', BigInt64Array.from([BigInt(ids.length)]), [1]),
-        scales: new ort.Tensor('float32', Float32Array.from([this.noise, this.length / speed, this.noiseW]), [3]),
+        scales: new ort.Tensor('float32', Float32Array.from([noise, length / speed, noiseW]), [3]),
       };
-      if (this.session.inputNames.includes('sid')) feeds.sid = new ort.Tensor('int64', BigInt64Array.from([0n]), [1]);
+      if (this.hasSid) feeds.sid = new ort.Tensor('int64', BigInt64Array.from([BigInt(sid)]), [1]);
```

Also add `get moodNames() { return Object.keys(this.moods); }` to the class, for the worker's ready message.
Leave `phonemize()` itself unchanged.

## 3. `live/js/speech-worker.js`

```diff
@@ loadOwn
   const v = await PiperVoice.load(ort, espeak, own + 'taylor.onnx', own + 'taylor.onnx.json');
-  return { name: 'her own voice', generate: (text, _voice, speed) => v.synth(text, speed) };
+  return { name: 'her own voice', moods: v.moodNames, generate: (text, _voice, speed, mood) => v.synth(text, speed, mood) };
@@ pump
-      const out = await engine.generate(m.text, m.voice, m.speed);
+      const out = await engine.generate(m.text, m.voice, m.speed, m.mood);   // Kokoro ignores the 4th argument
@@ init
-      postMessage({ type: 'ready', ms: performance.now() - t0, threads, engine: engine.name });
+      postMessage({ type: 'ready', ms: performance.now() - t0, threads, engine: engine.name, moods: engine.moods || [] });
```

## 4. `live/js/voice.js`

```diff
@@ LocalSpeech onmessage
-      if (m.type === 'ready') { this.ready = true; this.engineName = m.engine; this.onState('ready', m); }
+      if (m.type === 'ready') { this.ready = true; this.engineName = m.engine; this.moods = m.moods || []; this.onState('ready', m); }
@@ LocalSpeech.synth
-  synth(text, voice, speed) {
+  synth(text, voice, speed, mood) {
     const id = ++this.n;
-    return new Promise((res, rej) => { this.cb.set(id, { res, rej }); this.w.postMessage({ type: 'synth', id, text, voice, speed }); });
+    return new Promise((res, rej) => { this.cb.set(id, { res, rej }); this.w.postMessage({ type: 'synth', id, text, voice, speed, mood }); });
   }
@@ Voice constructor
     this.speedMul = 1;
+    this.mood = 'sunny';          // her voice's mood speaker; mind.js sets it per phrase via meta.mood
@@ Voice: new getter (next to `get engine()`)
+  // true when her own trained voice has mood speakers, so mood replaces the speedMul tempo nudges
+  get hasMoods() { return this.engine === 'phone' && !!(this.local && this.local.moods && this.local.moods.length); }
@@ say
-    const item = { text: String(text).trim(), clean, meta, gen: this.gen, buf: null };
-    item.ready = this._synth(clean, item.gen).then(b => { item.buf = b; }).catch(e => { item.err = e; this.onError(e); });
+    // the mood is fixed when the line is queued, not when the worker gets to it
+    const item = { text: String(text).trim(), clean, meta, gen: this.gen, buf: null, mood: meta.mood || this.mood };
+    item.ready = this._synth(clean, item.gen, item.mood).then(b => { item.buf = b; }).catch(e => { item.err = e; this.onError(e); });
@@ _synth
-  async _synth(text, gen) {
-    const speed = clamp(this.opts.speed * this.speedMul, 0.6, 1.6);
+  async _synth(text, gen, mood = 'sunny') {
+    // with mood speakers, the speaker already carries her tempo for that mood: don't stack the old nudges on it
+    const speed = clamp(this.opts.speed * (this.hasMoods ? 1 : this.speedMul), 0.6, 1.6);
@@ _synth, phone branch
-        const m = await this.local.synth(text, this.opts.deviceVoice, speed);
+        const m = await this.local.synth(text, this.opts.deviceVoice, speed, mood);
```

The cloud stand-in ignores mood.

## 5. `live/js/mind.js`: which mood she speaks in

Her `<feel>` vocabulary is FACES plus body.js `EXPR_ALIASES`. The voice has six moods trained from her character
brief. Map raw names first, where the voice needs a finer split than the face, then resolve aliases like body.js.

```js
import { EXPR_ALIASES } from './body.js';   // add to the existing body.js import if there is one

// her <feel> -> the voice's mood speaker (runtime_mood_patch.md). The voice never learned worry or sadness
// (her character has neither): worry stays sunny, and old losses are told "lightly, briefly, no weight" (ID §6), so
// sad is sunny too. Technical help is plain and calm (ID §14): serious is sunny. Skeptical / unimpressed / wary are
// her loving put-downs and sly reads: tease. firm is cold-adjacent and lasts ONE phrase (see _voiceMood).
const VOICE_MOOD_RAW = { tired: 'sleepy', sleepy: 'sleepy', bored: 'sleepy', drowsy: 'sleepy', lazy: 'sleepy',
  teasing: 'tease', flirty: 'tease', flirting: 'tease', cocky: 'tease', smug: 'tease', sheepish: 'tease', proud: 'tease',
  skeptical: 'tease', unimpressed: 'tease', suspicious: 'tease', wary: 'tease',
  serious: 'sunny', sad: 'sunny', upset: 'sunny', hurt: 'sunny', worried: 'sunny',
  firm: 'firm', stern: 'firm', guarded: 'firm',
  excited: 'bright', delighted: 'bright', playful: 'bright' };
const VOICE_MOOD_FACE = { neutral: 'sunny', smile: 'sunny', think: 'sunny', worried: 'sunny', sad: 'sunny',
  surprised: 'bright', grin: 'bright', laugh: 'bright', smug: 'tease', shy: 'tease', annoyed: 'flare', angry: 'flare',
  pout: 'sleepy' };
function voiceMoodOf(name, s) {
  if (!name || (Number.isFinite(s) && s < 0.4)) return null;        // a faint feel doesn't change her voice
  const n = String(name).toLowerCase();
  return VOICE_MOOD_RAW[n] || VOICE_MOOD_FACE[EXPR_ALIASES[n] || n] || null;
}
```

In `_act()`, record every feel, including names VALENCE doesn't list (a firm feel arms one firm phrase instead of
colouring the next 90 s), and drop the speedMul nudge when the voice has moods:

```diff
     if (tag === 'feel') {
       const [name, s] = body.split(/[\s,]+/);
       const n = (name || '').toLowerCase();
       const st = parseFloat(s);
+      const sv = Number.isFinite(st) ? st : 0.6;
+      if (voiceMoodOf(n, sv) === 'firm') this.firmNext = true;
+      else this.voiceFeel = { name: n, s: sv, at: Date.now() };
       ...
-      if (!this.wall.on) this.voice.speedMul = /angry|annoyed/.test(n) ? 1.06 : /sad|worried/.test(n) ? 0.94 : 1;
+      if (!this.wall.on && !this.voice.hasMoods) this.voice.speedMul = /angry|annoyed/.test(n) ? 1.06 : /sad|worried/.test(n) ? 0.94 : 1;
```

A new method picks the mood when a line is said. Priority: one armed firm phrase, then a fresh feel, then her
energy. The wall arms firm for its FIRST phrase only ("Now what's makin' ya say that."): its next moves, the warm
confident explanation, the turn-it-back-on-you question and the "ANYWAY, ya eaten?" pivot, are warm (ID §7), so
they get her normal mood:

```js
  _voiceMood(now = Date.now()) {
    if (this.firmNext) { this.firmNext = false; return 'firm'; }   // one phrase: register drops, slows, pet names gone
    const f = this.voiceFeel;
    const m = f && now - f.at < 90e3 ? voiceMoodOf(f.name, f.s) : null;   // a feel colours the next ~90 s
    const low = this.life.s.asleep || (this.life.energyBand && this.life.energyBand() === 'sleepy');
    if (m && m !== 'firm' && !(low && m === 'sunny')) return m;
    return low ? 'sleepy' : 'sunny';
  }
```

Arm it where the wall rises, and again when the thread is dragged back (her one flat closing line, "Eat yer
sandwich."). Add `this.firmNext = false;` next to `this.wall = { on: false, ... }` in the constructor, then:

```diff
@@ _setWall
     this.wall = on ? { on: true, since: now, by, confidence, reason } : { on: false, since: 0, by: null, confidence: null, reason };
+    if (on) this.firmNext = true;      // the opener only (_voiceMood spends it on the next phrase)
@@ the 'dragged back' branch of the wall trigger (input side)
         if (w.confidence === 'high') this.wall.confidence = 'high';
+        this.firmNext = true;            // the stairs collapse: one flat closing line
         this.store.log('wall', { on: true, reason: 'dragged back', match: w.match });
```

When she raises the wall herself, `_speak()` calls `_setWall(true, 'her')` before `voice.say`, so the phrase that
raised it is the firm one.

Pass it with every phrase:

```diff
-    this.voice.say(sp.text, { rec, part });
+    this.voice.say(sp.text, { rec, part, mood: this._voiceMood() });
```

In `_snap()`, the reflex words ("Hey.", "Don't.", "Nope.", "Hands.") are a boundary, not comic exasperation:

```diff
-      this.voice.speedMul = 1.15;
-      this.voice.say(word, meta);
+      if (!this.voice.hasMoods) this.voice.speedMul = 1.15;
+      this.voice.say(word, { ...meta, mood: 'firm' });
       this.voice.speedMul = 1;
```

Optional: in `_setWall()`, keep `this.voice.speedMul = on ? 0.9 : 1` only when `!this.voice.hasMoods`. The firm
speaker is already about 10% slower and lower.

## Mapping table (for reference)

| her state | voice mood (sid) |
|---|---|
| neutral, smile, think, worried, sad, upset, hurt, serious, weak feel (< 0.4), default | sunny (0) |
| smug, shy, teasing, flirty, cocky, proud, sheepish, skeptical, unimpressed, suspicious, wary | tease (1) |
| grin, laugh, surprised, excited, delighted, playful | bright (2) |
| annoyed, angry, irritated, mad, disgusted | flare (3) |
| ONE phrase: the wall's opener, the dragged-back closing line, the snap word, a firm / stern / guarded feel | firm (4) |
| asleep or energy band "sleepy" (unless a fresh non-sunny feel), tired, bored, pout | sleepy (5) |
| never selected (coverage sentences, training only) | plain (6) |

## Check after applying

- Open the app with the v2 voice. Her settings panel's voice line should still say "her own trained voice".
  - `<feel>angry 0.8</feel>` then a line: faster, higher, louder.
  - `<feel>smug</feel>`: lower, slower, sliding.
  - Night or low energy: low and slow.
  - The wall: the opener is firm; the explanation and the "ya eaten?" pivot that follow are her normal warm voice.
- In the browser console, `new PiperVoice(...)` → `v.phonemize(normText("ridin' with ol' Taylor, hon"))` with `dropG`
  must give `ɹˈaɪdɪn wɪð ˈoʊl tˈeɪlɚ, hˈʌn`. That's the training-side form; compare with
  `node voice_pod/ids_v2.mjs` on the same line.
- `export.sh` already checks the mood settings by ear-proxy (Whisper + the meter) in `out/phone2/mood_check.txt`.
