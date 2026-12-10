import sys
p = '/home/user/kyoko-agent/taylor/live/js/mind.js'
s = open(p, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit('expected %d, found %d: %r' % (count, n, old[:80]))
    s = s.replace(old, new)

rep("""  askOf, herWallAllowed, WALL_LEAK, wallSeed, priceIn,
} from './self.js';
""", """  askOf, herWallAllowed, WALL_LEAK, wallSeed, priceIn,
} from './self.js';
import { privateCheck, privateLine, pastClaims, PAST_LINE, dayStartOf, ownerModel } from './guards.js';
""")

rep("""  CLOTHES: "[Your eyes catch their face, not their clothes. What they've got on, they tell you; ask.]",
};""", """  CLOTHES: "[Your eyes catch their face, not their clothes. What they've got on, they tell you; ask.]",
  // his own morning, errands or browsing with nothing on record from then (js/guards.js)
  PAST: PAST_LINE,
};""")

rep("""    this._links = new Map(); this._intents = []; this._finds = []; this._manifestCache = { key: null, text: null };
""", """    this._links = new Map(); this._intents = []; this._finds = []; this._manifestCache = { key: null, text: null };
    this._talkAt = []; this._acts = [];   // when they talked before now, and when he did something (the invented-past gate)
""")

rep("""    const now = Date.now();
    this.lastEvent = now; this.lastHeard = now; this.unanswered = 0; this.followups = 0;
    this.life.onHeard(now);
    const d = this.store.data;
    d.stats.lastHeard = now;
    if (!d.stats.firstMet) d.stats.firstMet = now;
""", """    const now = Date.now();
    if (this.lastHeard) { this._talkAt.push(this.lastHeard); if (this._talkAt.length > 50) this._talkAt.shift(); }
    this.lastEvent = now; this.lastHeard = now; this.unanswered = 0; this.followups = 0;
    this.life.onHeard(now);
    const d = this.store.data;
    d.stats.lastHeard = now;
    if (!d.stats.firstMet) d.stats.firstMet = now;
    // their latest words, so a lookup they ask for can carry their own terms (js/guards.js, serve.py): saved at once,
    // before anything he does with them can reach the server
    d.stats.lastWords = quoted.slice(0, 600);
    this.store.save(true);
""")

rep("""    const rec = this.record = { id, kind, event: ev.live, parts: [], spoke: false, says: [], ask, wallCue, mirrorAsk };
""", """    const rec = this.record = { id, kind, at: now, event: ev.live, parts: [], spoke: false, says: [], ask, wallCue, mirrorAsk };
""")

rep("""          } else if (att.regen === 'woke') {
            extraLine = WOKE_LINE;
""", """          } else if (att.regen === 'woke') {
            extraLine = WOKE_LINE;
          } else if (att.regen === 'past') {
            extraLine = PAST_LINE;
""")

rep("""            if (isRestated(fs.text, att.input, { quote: att.quote })) return this._abortAttempt(att, 'restated', text);
            if (WOKE_RE.test(fs.text)) return this._abortAttempt(att, 'woke', text);
          }
        }
      }
""", """            if (isRestated(fs.text, att.input, { quote: att.quote })) return this._abortAttempt(att, 'restated', text);
            if (WOKE_RE.test(fs.text)) return this._abortAttempt(att, 'woke', text);
          }
        }
        // no invented past: each finished sentence of his first thought is read as it lands
        if (this._pastIn(att, body, false)) return this._abortAttempt(att, 'past', text);
      }
""")

rep("""    if (isFirst && res.regen && att.canRegen && !att.released) return this._abortAttempt(att, res.regen, text);
    // a provisional wall his own thinking confirms is a real one
""", """    if (isFirst && res.regen && att.canRegen && !att.released) return this._abortAttempt(att, res.regen, text);
    if (isFirst && att.canRegen && !att.released && this._pastIn(att, this._afterPrefill(att, text), true)) return this._abortAttempt(att, 'past', text);
    // no regeneration left (or a later thought): the sentence goes from what he keeps, never into his history
    if (res.final && !this.wall.on) res.final = this._pastCut(res.final, att);
    // a provisional wall his own thinking confirms is a real one
""")

rep("""    const sp = checkSpeech(text, { manifest: this.manifest(), wall: this.wall.on || att.kind === 'snap', facePresent: this._face(),
      notificationsOn: !!(h.notifications && h.notifications.enabled), ask: att.ask, ...this._speechCtx(att) });
""", """    const sp = checkSpeech(text, { manifest: this.manifest(), wall: this.wall.on || att.kind === 'snap', facePresent: this._face(),
      notificationsOn: !!(h.notifications && h.notifications.enabled), ask: att.ask, ...this._speechCtx(att) });
    // a morning, an errand or a browse of his own that his records don't back: the say goes, like a claim with nothing behind it
    if (!sp.drop && !this.wall.on) {
      const past = this._pastFirst(sp.text, att);
      if (past) {
        sp.violations.push({ kind: 'claim', claimKey: 'PAST', match: past.clause, allowed: false });
        sp.drop = true;
        this.store.log('past_cut', { where: 'say', text: past.sentence, mark: past.mark, kind: past.kind, attempt: att.n });
      }
    }
""")

rep("""    if ((o.kind === 'spont' || o.kind === 'followup') && rec.spoke) this.unanswered++;
    this._setWait(att && att.gotWait ? att.wait : null);
""", """    if ((o.kind === 'spont' || o.kind === 'followup') && rec.spoke) this.unanswered++;
    if (rec.spoke || rec.parts.some(p => p.tag === 'do' && !p.dropped)) { this._acts.push(t); if (this._acts.length > 50) this._acts.shift(); }
    this._setWait(att && att.gotWait ? att.wait : null);
""")

# helpers, placed before _nativeVerdict
rep("""  _nativeVerdict(att) {
""", """  // what his records hold, for the invented-past gate: [{ kind, at }]. Only what's older than this turn counts.
  _pastCtx(now, since) {
    const acts = [];
    const add = (kind, at) => { const t = typeof at === 'number' ? at : Date.parse(at); if (Number.isFinite(t) && t < since) acts.push({ kind, at: t }); };
    for (const f of this._finds) add('browse', f.at);
    for (const i of this._intents) add('browse', i.at);
    const R = this.records || {}, self = R.self || {};
    for (const b of self.bookmarks || []) add('browse', b && b.at);
    for (const p of Object.values(self.prefs || {})) if (p && p.kind === 'interest') { add('browse', p.first); add('browse', p.last); }
    for (const e of self.ledger || []) add('ledger', e && e.at);
    for (const e of self.archive || []) add('archive', e && e.at);
    for (const e of self.notes || []) add('notes', e && e.at);
    for (const e of R.autobiography || []) add('notes', e && e.at);
    if (self.firstWords) add('self', self.firstWords.at);
    for (const t of this._acts) add('self', t);
    const st = (this.store.data && this.store.data.stats) || {};
    for (const t of this._talkAt) add('talk', t);
    // their words in this turn aren't "earlier": a second's grace either side of the turn
    if (st.lastHeard && st.lastHeard < since - 1000) add('talk', st.lastHeard);
    if (st.firstMet && st.firstMet < since - 1000) add('talk', st.firstMet);
    for (const e of this.recent) add('event', e.ts);
    if (this.bus && this.bus.recent) {
      for (const e of this.bus.recent(200)) {
        if (!e) continue;
        const what = e.data && e.data.what;
        add(e.kind === 'self.result' && (what === 'search' || what === 'read') ? 'browse'
          : /^self\\./.test(e.kind) ? 'self' : /^(?:speech\\.text|typed\\.text)$/.test(e.kind) ? 'talk' : 'event', e.ts);
      }
    }
    const names = ownerModel(this.store.data).names.filter(n => !n.soft).map(n => n.term);
    return { now, since, dayStart: dayStartOf(now, clock(now).texas.hour), acts, names };
  }

  _pastAt(att) {
    if (!att.pastCtx) att.pastCtx = this._pastCtx(Date.now(), att.rec && att.rec.at ? att.rec.at : Date.now());
    return att.pastCtx;
  }

  // the first claim in a text nothing on record backs, or null
  _pastFirst(text, att) { return pastClaims(text, this._pastAt(att)).find(c => !c.backed) || null; }

  // his first thought as it streams: only sentences that are finished, each once
  _pastIn(att, text, final) {
    if (this.wall.on) return null;
    const ss = splitSentences(text);
    const n = final ? ss.length : ss.length - 1;
    const from = att.pastN || 0;
    if (n <= from) return null;
    att.pastN = n;
    const hit = this._pastFirst(ss.slice(from, n).join(''), att);
    if (hit) {
      att.pastHit = hit;
      this.store.log('past_cut', { where: 'think', text: hit.sentence, mark: hit.mark, kind: hit.kind, attempt: att.n });
    }
    return hit;
  }

  // a kept thought loses the sentences that claim a past nothing backs
  _pastCut(final, att) {
    const bad = pastClaims(final, this._pastAt(att)).filter(c => !c.backed);
    if (!bad.length) return final;
    let out = final;
    for (const c of bad) {
      const i = out.indexOf(c.sentence);
      if (i >= 0) out = out.slice(0, i) + out.slice(i + c.sentence.length);
      this.store.log('past_cut', { where: 'thought', text: c.sentence, mark: c.mark, kind: c.kind, attempt: att.n });
    }
    return out.replace(/\\s{2,}/g, ' ').trim();
  }

  _nativeVerdict(att) {
""")

# the privacy gate in _do
rep("""    const blocked = this._needs(verb, arg);
    if (blocked) { S.log('do', { verb, arg, blocked: blocked.why }); this.U.action(verb, arg, { blocked: blocked.why }); this._pend(blocked.bracket); return; }
""", """    const blocked = this._needs(verb, arg);
    if (blocked) { S.log('do', { verb, arg, blocked: blocked.why }); this.U.action(verb, arg, { blocked: blocked.why }); this._pend(blocked.bracket); return; }
    // their business stays off the web: a search or a link carrying what he knows about them goes nowhere unless their
    // latest words asked for that lookup (js/guards.js; serve.py holds the same line)
    if ((verb === 'search' || verb === 'read') && arg) {
      const pc = privateCheck(arg, { memory: d, lastWords: d.stats.lastWords || '', lastHeard: d.stats.lastHeard || 0, now });
      if (!pc.ok) {
        const terms = pc.hits.map(h => h.show);
        S.log('do', { verb, arg, blocked: 'their business', terms });
        S.log('private_blocked', { verb, terms, where: 'page' });
        this.U.action(verb, arg, { blocked: 'their business' });
        this._pend(privateLine(verb, pc.hits));
        return 'dropped';
      }
      if (pc.asked) S.log('private_asked', { verb, terms: pc.hits.map(h => h.show) });
    }
""")

# _search: seenTopic only after it went out; server's private refusal
rep("""    const intent = { kind: 'search', q, at: now };
    this._intents.push(intent);
    if (this.records && this.records.seenTopic) this.records.seenTopic(q, now);
    let text;
    try {
      const r = await this._sideFetch(BRAIN.base + '/api/chat', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: BRAIN.searchModel, ...BRAIN.searchSampling,
          messages: [{ role: 'system', content: SEARCH_SYSTEM }, { role: 'user', content: q }],
          venice_parameters: { ...BRAIN.venice, enable_web_search: 'on' } }),
      });
      if (!r.ok) throw new Error('search ' + r.status);
""", """    const intent = { kind: 'search', q, at: now };
    this._intents.push(intent);
    let text;
    try {
      const r = await this._sideFetch(BRAIN.base + '/api/chat', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: BRAIN.searchModel, ...BRAIN.searchSampling,
          messages: [{ role: 'system', content: SEARCH_SYSTEM }, { role: 'user', content: q }],
          venice_parameters: { ...BRAIN.venice, enable_web_search: 'on' } }),
      });
      const held = await this._privateRefusal(r, 'search');
      if (held) text = held;
      else {
      if (!r.ok) throw new Error('search ' + r.status);
      if (this.records && this.records.seenTopic) this.records.seenTopic(q, now);
""")
rep("""      text = `[Your search for "${q}" came back:\\n${t}]`;
      this._found(t, now);
    } catch (e) {
      text = `[Your search for "${q}" didn't go through.]`;
    }
""", """      text = `[Your search for "${q}" came back:\\n${t}]`;
      this._found(t, now);
      }
    } catch (e) {
      text = `[Your search for "${q}" didn't go through.]`;
    }
""")
rep("""      const r = await this._sideFetch(BRAIN.base + '/api/fetch', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url }) });
      const d = await r.json();
      if (d.error) throw new Error(d.error);
""", """      const r = await this._sideFetch(BRAIN.base + '/api/fetch', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url }) });
      const held = await this._privateRefusal(r, 'read');
      if (held) throw Object.assign(new Error('private'), { held });
      const d = await r.json();
      if (d.error) throw new Error(d.error);
""")
rep("""    } catch (e) {
      text = `[Couldn't open ${url}.]`;
    }
""", """    } catch (e) {
      text = e && e.held ? e.held : `[Couldn't open ${url}.]`;
    }
""")
rep("""  // what his searches and pages brought back lately (a ledger price has to be in one of these)
""", """  // serve.py's second gate held a search or a link back (their business): the bracket he gets, or null
  async _privateRefusal(r, what) {
    if (!r || r.status !== 403) return null;
    let j = null;
    try { j = await r.clone().json(); } catch (e) { return null; }
    if (!j || !j.private) return null;
    const hits = (Array.isArray(j.terms) ? j.terms : []).map(t => ({ term: String(t), show: String(t) }));
    this.store.log('private_blocked', { verb: what, terms: hits.map(h => h.show), where: 'server' });
    return privateLine(what, hits);
  }

  // what his searches and pages brought back lately (a ledger price has to be in one of these)
""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
