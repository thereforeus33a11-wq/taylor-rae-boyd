// Her mind. Everything she does comes out of one stream from the model, as tags in the order they happen:
// <think> private thought, <say> speech (spoken phrase by phrase while it's still being written), <feel> face,
// <look> eyes, <do> actions, <wait> how long until she'd act on her own. She can be cut off at any word;
// her memory of the moment is rewritten to what you actually heard, and she's told what she didn't get to say.

const TAGS = ['think', 'say', 'feel', 'look', 'do', 'wait'];
const OPEN_RE = /<\s*(think|say|feel|look|do|wait)\s*>/i;
const CLOSE_RE = /<\s*\/\s*(think|say|feel|look|do|wait)\s*>/i;
const LOOKS = ['at', 'away', 'down', 'up', 'left', 'right'];
const ACTIONS = ['search', 'read', 'remember', 'me', 'gossip', 'told', 'notebook', 'activity', 'temp', 'sleep', 'wake', 'quiet'];
const ME_KINDS = ['like', 'hate', 'want', 'interest', 'habit'];

const RULES = `
# Reminders
- Only the brackets are true right now. They're the phone's owner; gender unknown until they say.
- Interruptions only come from them: never end a say with a dash to fake one.
- Your small body movements happen by themselves; <do> is only for the listed actions. One <wait>, last.`;

const mmss = ms => { const s = Math.round(ms / 1000); return s < 90 ? `${s} s` : s < 5400 ? `${Math.round(s / 60)} min` : `${(s / 3600).toFixed(1)} h`; };

export class Mind {
  constructor({ store, life, voice, body, eyes, ears, ui, settings, persona }) {
    Object.assign(this, { store, life, voice, body, eyes, ears, ui, settings, persona });
    this.busy = false;
    this.turnId = 0;
    this.abort = null;
    this.pending = [];            // things that happened that she hasn't reacted to yet
    this.cut = null;              // how she was last interrupted
    this.lastEvent = Date.now();  // last time anything happened between you
    this.nextOwn = Date.now() + 45e3;
    this.unanswered = 0;          // times she spoke up on her own without a reply
    this.record = null;           // the moment being performed now
    this._sayId = 0;
    voice.onPhrase = (text, meta) => {
      body.phrase(text);
      ui.caption(text);
      if (this.record && meta.rec === this.record) meta.part.played = true;
    };
  }

  // ---------------------------------------------------------------------------------------------------------
  // what reaches her

  hear(text, how = 'say') {
    const quoted = String(text).replace(/\s+/g, ' ').trim();
    if (!quoted) return;
    this.lastEvent = Date.now();
    this.unanswered = 0;
    this.life.onHeard();
    const d = this.store.data;
    d.stats.lastHeard = Date.now();
    if (!d.stats.firstMet) d.stats.firstMet = Date.now();
    this._emergency = this.life.isEmergency(quoted);
    if (this.life.s.asleep && this._emergency) {
      this.life.wake();
      this.body.setAsleep(false);
      this.pending.push('[That woke you up: it sounded serious.]');
    }
    this.turn(how === 'type' ? `They type: "${quoted}"` : `They say: "${quoted}"`);
  }

  perceive(what) {
    // camera changes: noted for next time, and an arrival after a while can make her react
    const away = Date.now() - this.lastEvent;
    this.pending.push(`[Camera: ${what}.]`);
    if (this.pending.length > 6) this.pending.splice(0, this.pending.length - 6);
    if (what === 'arrived' || what.startsWith('they just showed up')) {
      if (!this.busy && !this.voice.speaking && away > 90e3 && !this.life.s.asleep) {
        this.lastEvent = Date.now();
        this.turn(null);
      }
    }
  }

  // you started talking over her (or over her thinking)
  interrupt() {
    const inFlight = this.busy;
    if (this.abort) this.abort.abort();
    const c = this.voice.stop();
    this.body.setThinking(false);
    this.busy = false;
    if (c.wasSpeaking || c.rest || inFlight) {
      this._applyCut(c);
      // the last line they did hear in full, so she knows where she left off
      const done = (this.record?.parts || []).filter(p => p.tag === 'say' && p.finished && !p.dropped);
      c.lastLine = done.length ? done[done.length - 1].text : '';
      this.cut = c;
    }
    return c;
  }

  // it was only a noise; if she'd been cut off for nothing, she can pick it back up
  falseAlarm() {
    if (this.cut && (this.cut.heard || this.cut.rest)) {
      setTimeout(() => {
        if (this.busy || this.voice.speaking || !this.cut) return;
        this.turn('[You stopped because it sounded like they were about to talk, but they didn\'t say anything.]');
      }, 500);
    }
  }

  // called about once a second
  tick() {
    this.life.tick();
    this.body.setAsleep(this.life.s.asleep);
    this.body.setTired(this.life.s.needs.energy < 35);
    if (this.busy || this.voice.speaking || (this.ears && this.ears.state === 'speech')) return;
    if (this.life.s.asleep || this.life.isQuiet()) return;
    if (Date.now() >= this.nextOwn) this.turn(null);
  }

  // ---------------------------------------------------------------------------------------------------------
  // one moment of her

  _system() {
    const d = this.store.data, L = [];
    L.push(this.persona);
    L.push('\n# What you carry right now (your own memory)');
    if (d.them.name) L.push(`- Their name: ${d.them.name}`);
    if (d.stats.firstMet) L.push(`- You first talked ${mmss(Date.now() - d.stats.firstMet)} ago.`);
    if (d.them.facts.length) L.push('- About them: ' + d.them.facts.slice(-25).join('; '));
    const ppl = Object.entries(d.people).slice(-10);
    if (ppl.length) L.push('- Other people: ' + ppl.map(([n, f]) => `${n} (${f.slice(-4).join('; ')})`).join(' · '));
    for (const k of ME_KINDS) if (d.me[k].length) L.push(`- You ${k === 'interest' ? 'are into' : k === 'habit' ? 'have a habit:' : k}: ${d.me[k].slice(-12).join('; ')}`);
    const untold = d.gossip.filter(g => !g.told).slice(-6);
    if (untold.length) L.push('- Gossip you haven\'t told: ' + untold.map(g => `${g.who}: ${g.what}`).join(' · '));
    if (d.notebook.length) L.push('- Notebook (latest): ' + d.notebook.slice(-5).map(n => n.line).join(' · '));
    if (d.summaries.length) L.push('- Earlier with them: ' + d.summaries.slice(-6).join(' '));
    if (d.thoughts.length) L.push('- Your last private thoughts: ' + d.thoughts.slice(-6).map(t => t.text).join(' / '));
    L.push(RULES);
    return L.join('\n');
  }

  _event(trigger) {
    const now = Date.now();
    const head = `[${this.life.context(now)} · camera: ${this.eyes ? this.eyes.describe() : 'camera off'}]`;
    const lines = [head];
    if (this.cut) {
      const c = this.cut;
      if (c.heard || c.rest) {
        lines.push(c.midWord
          ? `[They cut you off mid-word. What they heard you say ended: "${c.heard.slice(-90)}". You still had planned: "${c.rest.slice(0, 220)}"]`
          : `[They cut you off${c.heard ? ` after "${c.heard.slice(-90)}"` : c.lastLine ? ` right after "${c.lastLine.slice(-90)}"` : ' before you got to say anything'}.${c.rest ? ` You still had planned: "${c.rest.slice(0, 220)}"` : ''}]`);
      } else lines.push('[They started talking while you were still thinking.]');
      this.cut = null;
    }
    lines.push(...this.pending.splice(0));
    if (trigger) lines.push(trigger);
    else lines.push(`[Quiet for ${mmss(now - this.lastEvent)}. Nobody's said anything.${this.unanswered ? ` You've spoken up ${this.unanswered} time${this.unanswered > 1 ? 's' : ''} with no answer.` : ''}]`);
    return lines.join('\n');
  }

  async turn(trigger) {
    if (this.busy) this.interrupt();
    const id = ++this.turnId;
    const own = !trigger;
    this.busy = true;
    this.body.setThinking(true);
    this.nextOwn = Date.now() + 600e3;   // provisional; her <wait> sets the real one
    const event = this._event(trigger);
    const d = this.store.data;
    const messages = [{ role: 'system', content: this._system() }, ...d.history.slice(-24), { role: 'user', content: event }];
    const rec = this.record = { event, parts: [], spoke: false };
    d.history.push({ role: 'user', content: event }, { role: 'assistant', content: '' });
    rec.slot = d.history[d.history.length - 1];
    const ac = this.abort = new AbortController();
    let gotWait = false;
    try {
      for (let attempt = 0; attempt < 2; attempt++) {
        const r = await fetch('/api/chat', {
          method: 'POST', signal: ac.signal, headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            model: this.settings.model, messages, stream: true, max_tokens: 500, temperature: 0.9, top_p: 0.95,
            venice_parameters: { include_venice_system_prompt: false, enable_web_search: 'off' },
          }),
        });
        if (!r.ok) throw new Error(`brain ${r.status}: ${(await r.text()).slice(0, 200)}`);
        gotWait = await this._stream(r, rec, id);
        if (rec.parts.length || gotWait || id !== this.turnId) break;   // an empty reply gets one more try
        if (attempt === 1 && rec.raw && !/[<>]/.test(rec.raw)) {      // she answered in plain words, not tags
          const plain = rec.raw.replace(/\*[^*]*\*|\([^)]*\)/g, ' ').replace(/\s+/g, ' ').trim();
          for (const ph of plain.match(/[^.!?…]+[.!?…]*/g) || []) {
            const s = ph.trim(); if (!s) continue;
            const part = { tag: 'say', text: s, id: ++this._sayId };
            rec.parts.push(part); rec.spoke = true; this.voice.say(s, { rec, part });
          }
        }
      }
    } catch (e) {
      if (e.name !== 'AbortError') { console.warn(e); this.ui.error(String(e.message || e)); }
    } finally {
      if (id === this.turnId) { this.busy = false; this.body.setThinking(false); }
      this._writeRecord(rec);
      if (own && rec.spoke) this.unanswered++;
      if (!gotWait) this._setWait(own ? 240 : 120);
      d.stats.turns++;
      this.store.save();
      this._maybeCondense();
    }
  }

  // read the model's stream and act on each tag as soon as it's complete (speech: as soon as a phrase is)
  async _stream(r, rec, id) {
    const reader = r.body.getReader();
    const dec = new TextDecoder();
    let sse = '', buf = '', open = null, sayBuf = '', gotWait = false, raw = '';
    const emitSay = (txt) => {
      const t = txt.replace(/\s+/g, ' ').trim();
      if (!t) return;
      const part = { tag: 'say', text: t, id: ++this._sayId };
      rec.parts.push(part);
      rec.spoke = true;
      this.voice.say(t, { rec, part });
    };
    const flushPhrases = (final) => {
      // speak finished phrases while the rest is still being written
      for (;;) {
        const m = sayBuf.match(/^([\s\S]*?[.!?…](?:["'”’)]*)(?=\s)|[\s\S]{28,}?[,;:](?=\s))/);
        if (!m) break;
        emitSay(m[1]);
        sayBuf = sayBuf.slice(m[1].length);
      }
      if (final) { emitSay(sayBuf); sayBuf = ''; }
    };
    const handle = (tag, body) => {
      if (id !== this.turnId) return;
      if (tag === 'wait') { gotWait = true; this._setWait(parseFloat(body)); return; }
      rec.parts.push({ tag, text: body.trim() });
      this._act(tag, body.trim());
    };
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      sse += dec.decode(value, { stream: true });
      let nl;
      while ((nl = sse.indexOf('\n')) >= 0) {
        const line = sse.slice(0, nl).trim();
        sse = sse.slice(nl + 1);
        if (!line.startsWith('data:')) continue;
        const data = line.slice(5).trim();
        if (data === '[DONE]') continue;
        let delta = '';
        try { delta = JSON.parse(data).choices?.[0]?.delta?.content || ''; } catch (e) { continue; }
        buf += delta; raw += delta;
        // walk the buffer: open tags, contents, close tags
        for (;;) {
          if (!open) {
            const m = buf.match(OPEN_RE), c = buf.match(CLOSE_RE);
            if (c && (!m || c.index < m.index)) {
              // text sitting outside tags but followed by a closer (<say>A<say>B</say>): it was that tag's content
              const tag = c[1].toLowerCase(), stray = buf.slice(0, c.index).trim();
              buf = buf.slice(c.index + c[0].length);
              if (stray && id === this.turnId) { if (tag === 'say') { sayBuf += stray; flushPhrases(true); } else handle(tag, stray); }
              continue;
            }
            if (!m) break;   // keep it: a closer may still come
            open = m[1].toLowerCase();
            buf = buf.slice(m.index + m[0].length);
            continue;
          }
          // the tag ends at its </tag>, or (forgiving) where the next tag starts; a repeated <tag> also closes it
          let close = buf.search(new RegExp(`<\\s*/\\s*${open}\\s*>`, 'i'));
          let skip = null;
          const nx = buf.match(OPEN_RE);
          if (nx && (close < 0 || nx.index < close)) { close = nx.index; skip = nx[1].toLowerCase() === open ? nx[0].length : 0; }
          if (close < 0) {
            if (open === 'say') {
              const lt = buf.lastIndexOf('<');
              const safe = lt >= 0 ? buf.slice(0, lt) : buf;
              sayBuf += safe; buf = buf.slice(safe.length);
              flushPhrases(false);
            }
            break;
          }
          const content = buf.slice(0, close);
          buf = skip === null ? buf.slice(close).replace(/^<\s*\/\s*\w+\s*>/, '') : buf.slice(close + skip);
          if (open === 'say') { sayBuf += content; if (id === this.turnId) flushPhrases(true); else sayBuf = ''; }
          else handle(open, content);
          open = null;
        }
      }
    }
    if (open && id === this.turnId) {   // the stream ended inside a tag
      const rest = buf.replace(/<[^>]*$/, '');
      if (open === 'say') { sayBuf += rest; flushPhrases(true); } else if (rest.trim()) handle(open, rest);
    }
    rec.raw = raw;
    return gotWait;
  }

  _setWait(sec) {
    let s = Number.isFinite(sec) ? sec : 180;
    s = Math.max(25, Math.min(3600, s));
    if (this.unanswered > 0) s *= 1 + this.unanswered * 0.75;   // don't ping every quiet hour
    this.nextOwn = Date.now() + s * 1000;
  }

  // the assistant message in her history is what she did, with speech as actually heard
  _writeRecord(rec) {
    if (!rec.slot) return;
    const out = [];
    for (const p of rec.parts) {
      if (p.tag === 'say') {
        if (p.dropped) continue;
        out.push(`<say>${p.heard !== undefined ? p.heard : p.text}</say>`);
      } else if (p.tag === 'think') out.push(`<think>${p.text}</think>`);
      else if (p.tag === 'feel' || p.tag === 'look' || p.tag === 'do') out.push(`<${p.tag}>${p.text}</${p.tag}>`);
    }
    rec.slot.content = out.join('') || '<think>(said nothing)</think>';
  }

  _applyCut(c) {
    const rec = this.record;
    if (!rec) return;
    // phrases that finished were heard; the one playing was heard up to the cut; the rest never happened
    for (const p of rec.parts) {
      if (p.tag !== 'say') continue;
      if (p === c.part) { if (c.heard) p.heard = c.heard; else p.dropped = true; }
      else if (!p.finished) p.dropped = true;
    }
    this._writeRecord(rec);
    this.store.save();
  }

  // ---------------------------------------------------------------------------------------------------------
  // acting on a tag

  _act(tag, body) {
    const d = this.store.data;
    if (tag === 'think') {
      d.thoughts.push({ at: Date.now(), text: body.slice(0, 300) });
      this.store.log('thought', { text: body });
      this.ui.thought(body);
    } else if (tag === 'feel') {
      const [name, s] = body.split(/[\s,]+/);
      this.body.feel(name, parseFloat(s));
      const n = (name || '').toLowerCase();
      this.voice.speedMul = /angry|annoyed/.test(n) ? 1.06 : /sad|worried|tired/.test(n) ? 0.94 : 1;
    } else if (tag === 'look') {
      const w = body.toLowerCase().trim().split(/\W+/)[0];
      if (LOOKS.includes(w)) this.body.look(w);
    } else if (tag === 'do') {
      for (const line of body.split(/\n+|\s+·\s+/)) this._do(line.trim());
    }
  }

  _do(line) {
    if (!line) return;
    const m = line.match(/^([a-z]+)\s*:?\s*([\s\S]*)$/i);
    if (!m) return;
    const verb = m[1].toLowerCase(), arg = m[2].trim();
    if (!ACTIONS.includes(verb)) { this.store.log('unknown_action', { line }); return; }
    const d = this.store.data, S = this.store;
    // from bed she doesn't get up, browse or write: only a real emergency wakes her
    if (this.life.s.asleep && !this._emergency && ['wake', 'search', 'read', 'notebook', 'activity'].includes(verb)) {
      this.store.log('held_while_asleep', { verb, arg });
      return;
    }
    this.store.log('do', { verb, arg });
    this.ui.action(verb, arg);
    switch (verb) {
      case 'search': if (arg) this._search(arg); break;
      case 'read': { const u = (arg.match(/https?:\/\/\S+/) || [])[0]; if (u) this._read(u); break; }
      case 'remember': {
        const nm = arg.match(/(?:their|his|her|they're called|name)\s*(?:name)?\s*(?:is|'s|:)\s*([A-Z][\w'-]{1,20})/i);
        if (nm && /name/i.test(arg)) d.them.name = nm[1];
        const pm = arg.match(/^([A-Z][\w'-]+)\s*[:\-–]\s*(.+)$/);
        if (pm && !/^(they|them|their|he|she|i)$/i.test(pm[1])) { (d.people[pm[1]] = d.people[pm[1]] || []).push(pm[2].slice(0, 160)); }
        else S.addUnique(d.them.facts, arg);
        break;
      }
      case 'me': {
        const mm = arg.match(/^(like|hate|want|interest|habit)s?\s*:?\s*(.+)$/i);
        if (mm) S.addUnique(d.me[mm[1].toLowerCase()], mm[2]);
        break;
      }
      case 'gossip': { const [who, ...rest] = arg.split('|'); if (rest.length) d.gossip.push({ who: who.trim().slice(0, 40), what: rest.join('|').trim().slice(0, 240), at: Date.now(), told: false }); break; }
      case 'told': { const g = d.gossip.find(x => !x.told && x.who.toLowerCase().includes(arg.toLowerCase().slice(0, 12))); if (g) g.told = true; break; }
      case 'notebook': if (arg) d.notebook.push({ at: Date.now(), line: arg.slice(0, 200) }); break;
      case 'activity': { const [what, where] = arg.split('@').map(x => x && x.trim()); this.life.setActivity(what, where); break; }
      case 'temp': { const n = Math.round(parseFloat(arg)); if (Number.isFinite(n) && n !== 0) this.life.warm(Math.max(-15, Math.min(5, n))); break; }
      case 'sleep': this.life.sleep(); this.body.setAsleep(true); break;
      case 'wake': this.life.wake(); this.body.setAsleep(false); break;
      case 'quiet': this.life.quiet(parseFloat(arg) || 20); break;
    }
    d.life = this.life.s;
    this.store.save();
  }

  // ---------------------------------------------------------------------------------------------------------
  // tools

  async _search(q) {
    try {
      const r = await fetch('/api/chat', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: this.settings.searchModel, max_tokens: 600, temperature: 0.3,
          messages: [
            { role: 'system', content: 'Search the web for the query. Report what you found in 4-8 short, plain, factual bullet points, each ending with the source site name in parentheses. No intro, no advice.' },
            { role: 'user', content: q },
          ],
          venice_parameters: { enable_web_search: 'on', include_venice_system_prompt: false },
        }),
      });
      const d = await r.json();
      const text = (d.choices?.[0]?.message?.content || 'nothing useful came up').slice(0, 2500);
      this._result(`[Your search for "${q}" came back:\n${text}]`);
    } catch (e) {
      this._result(`[Your search for "${q}" didn't go through.]`);
    }
  }

  async _read(url) {
    try {
      const r = await fetch('/api/fetch', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url }) });
      const d = await r.json();
      if (d.error) throw new Error(d.error);
      this._result(`[You read ${url}${d.title ? ` ("${d.title.slice(0, 100)}")` : ''}:\n${d.text.slice(0, 2500)}]`);
    } catch (e) {
      this._result(`[Couldn't open ${url}.]`);
    }
  }

  _result(text) {
    this.pending.push(text);
    this.store.log('result', { text: text.slice(0, 400) });
    // react when there's room for it; otherwise it waits for the next moment
    const go = () => {
      if (this.busy || this.voice.speaking || (this.ears && this.ears.state === 'speech')) { setTimeout(go, 1500); return; }
      if (this.pending.includes(text)) this.turn('[Something you were waiting on came back.]');
    };
    setTimeout(go, 800);
  }

  // older conversation gets condensed into a few lines in her own words
  async _maybeCondense() {
    const d = this.store.data;
    if (d.history.length <= 40 || this._condensing) return;
    this._condensing = true;
    const old = d.history.slice(0, 16);
    try {
      const r = await fetch('/api/chat', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: this.settings.model, max_tokens: 250, temperature: 0.5,
          messages: [
            { role: 'system', content: 'You are Taylor Clementine\'s memory. Condense this stretch of her life into 2-5 short first-person lines in her own voice: what happened, what she learned about them, anything promised or unresolved. Plain text, no tags.' },
            { role: 'user', content: old.map(m => (m.role === 'user' ? 'WHAT HAPPENED: ' : 'TAYLOR: ') + m.content).join('\n') },
          ],
          venice_parameters: { include_venice_system_prompt: false },
        }),
      });
      const j = await r.json();
      const s = (j.choices?.[0]?.message?.content || '').trim();
      if (s) {
        d.summaries.push(s.replace(/\s+/g, ' ').slice(0, 600));
        d.history.splice(0, old.length);
        this.store.save();
      }
    } catch (e) { /* try again later */ } finally { this._condensing = false; }
  }
}
