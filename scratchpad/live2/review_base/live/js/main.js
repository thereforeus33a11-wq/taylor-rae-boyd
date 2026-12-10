// Wires her together: rig (how she looks), body (how she moves), voice, ears, eyes, life clock, memory, mind.

import { Rig } from './rig.js';
import { Body } from './body.js';
import { Voice } from './voice.js';
import { Ears } from './ears.js';
import { Life } from './life.js';
import { Store } from './store.js';
import { Mind } from './mind.js';

const $ = s => document.querySelector(s);
const KOKORO = ['af_bella', 'af_heart', 'af_nicole', 'af_sarah', 'af_sky', 'af_jessica', 'af_river', 'af_nova', 'af_kore', 'af_aoede', 'af_alloy'];
const VIEWS = { face: [640, 110, 440, 420], bust: [470, 30, 780, 1050], full: [0, 0, 1696, 2528] };
const DEFAULTS = { model: 'venice-uncensored-role-play', searchModel: 'venice-uncensored-1-2', engine: 'phone', ears: 'phone', voice: 'af_bella', speed: 1.0,
  framing: 'bust', captions: true, builder: false, listen: true, camera: true };

let settings = { ...DEFAULTS };
try { settings = { ...DEFAULTS, ...JSON.parse(localStorage.getItem('taylor.settings') || '{}') }; } catch (e) {}
const saveSettings = () => { try { localStorage.setItem('taylor.settings', JSON.stringify(settings)); } catch (e) {} };

let ctx, rig, body, voice, ears, eyes, life, store, mind;
const ui = {};

// --- little UI helpers -------------------------------------------------------------------------------------
let capT = 0, heardT = 0, toastT = 0;
ui.caption = (text) => {
  if (!settings.captions) return;
  const el = $('#caption');
  el.replaceChildren(Object.assign(document.createElement('span'), { textContent: text }));
  el.style.opacity = 1;
  clearTimeout(capT);
  capT = setTimeout(() => { if (!voice || !voice.speaking) el.style.opacity = 0; }, 4500);
};
ui.heard = (text) => {
  const el = $('#heard');
  el.textContent = '“' + text + '”';
  el.style.opacity = 1;
  clearTimeout(heardT);
  heardT = setTimeout(() => { el.style.opacity = 0; }, 3500);
};
ui.toast = (text, ms = 3500) => {
  const el = $('#toast');
  el.textContent = text; el.style.opacity = 1;
  clearTimeout(toastT);
  toastT = setTimeout(() => { el.style.opacity = 0; }, ms);
};
ui.error = (msg) => ui.toast(msg.length > 140 ? msg.slice(0, 140) + '…' : msg, 6000);
const thoughts = [], actions = [];
ui.thought = (t) => { thoughts.push([new Date(), t]); if (thoughts.length > 40) thoughts.shift(); if (settings.builder) renderBuilder(); };
ui.action = (v, a) => { actions.push([new Date(), v, a]); if (actions.length > 40) actions.shift(); if (settings.builder) renderBuilder(); };

function setState() {
  let s = 'here';
  if (!life) s = '…';
  else if (life.s.asleep) s = 'asleep';
  else if (ears && ears.state === 'speech') s = 'listening';
  else if (voice && voice.speaking) s = 'talking';
  else if (mind && mind.busy) s = 'thinking';
  else if (life.isQuiet()) s = 'phone face-down';
  $('#state').textContent = s;
}

function renderBuilder() {
  if (!life || !store) return;
  const d = store.data, s = life.s, n = s.needs;
  $('#bState').textContent = `${life.context()}\n\nneeds  energy ${n.energy | 0}  hunger ${n.hunger | 0}  social ${n.social | 0}\n       boredom ${n.boredom | 0}  comfort ${n.comfort | 0}  stress ${n.stress | 0}\nbike ${s.bike | 0}   next on her own in ${mind ? Math.max(0, Math.round((mind.nextOwn - Date.now()) / 1000)) : '-'} s`;
  const fill = (el, rows) => el.replaceChildren(...rows.slice(-14).reverse().map(([t, ...x]) => {
    const li = document.createElement('li');
    li.append(document.createTextNode(x.join(': ') + ' '), Object.assign(document.createElement('small'), { textContent: t.toLocaleTimeString() }));
    return li;
  }));
  fill($('#bThoughts'), thoughts);
  fill($('#bActions'), actions);
  const me = Object.entries(d.me).filter(([, v]) => v.length).map(([k, v]) => `${k}: ${v.slice(-6).join('; ')}`).join('\n');
  $('#bMemory').textContent = [
    d.them.name ? `their name: ${d.them.name}` : 'their name: (unknown)',
    d.them.facts.length ? `about them: ${d.them.facts.slice(-8).join('; ')}` : '',
    me, d.gossip.length ? `gossip: ${d.gossip.slice(-4).map(g => `${g.who}${g.told ? ' (told)' : ''}: ${g.what}`).join(' · ')}` : '',
    d.notebook.length ? `notebook: ${d.notebook.slice(-4).map(x => x.line).join(' · ')}` : '',
    `history ${d.history.length} msgs · summaries ${d.summaries.length} · turns ${d.stats.turns}`,
  ].filter(Boolean).join('\n');
}

// --- settings panel ----------------------------------------------------------------------------------------
function initSettings() {
  const sv = $('#sVoice');
  for (const v of KOKORO) sv.append(new Option(v.replace('af_', '').replace(/^./, c => c.toUpperCase()), v));
  sv.value = settings.voice;
  $('#sEngine').value = settings.engine;
  $('#sEars').value = settings.ears;
  $('#sEars').onchange = (e) => { settings.ears = e.target.value; if (ears) ears.setWhere(settings.ears); saveSettings(); };
  $('#sEngine').onchange = (e) => { settings.engine = e.target.value; if (voice) voice.setEngine(settings.engine); saveSettings(); };
  const showVoice = () => { if (!$('#settings').hidden) { $('#sVoiceState').textContent = voice ? voice.describe() : ''; $('#sEarsState').textContent = ears ? ears.describe() : ''; setTimeout(showVoice, 1000); } };
  $('#sSpeed').value = settings.speed;
  $('#sModel').value = settings.model;
  $('#sFrame').value = settings.framing;
  $('#sCaptions').checked = settings.captions;
  $('#sBuilder').checked = settings.builder;
  $('#menu').onclick = () => { $('#settings').hidden = !$('#settings').hidden; showVoice(); };
  $('#sClose').onclick = () => { $('#settings').hidden = true; };
  sv.onchange = () => { settings.voice = sv.value; if (voice) voice.opts.voice = sv.value; saveSettings(); };
  $('#sSpeed').oninput = (e) => { settings.speed = parseFloat(e.target.value); if (voice) voice.opts.speed = settings.speed; saveSettings(); };
  $('#sModel').onchange = (e) => { settings.model = e.target.value; saveSettings(); };
  $('#sFrame').onchange = (e) => { settings.framing = e.target.value; rig && rig.setView(VIEWS[settings.framing]); saveSettings(); };
  $('#sCaptions').onchange = (e) => { settings.captions = e.target.checked; if (!settings.captions) $('#caption').style.opacity = 0; saveSettings(); };
  $('#sBuilder').onchange = (e) => { settings.builder = e.target.checked; $('#builder').hidden = !settings.builder; renderBuilder(); saveSettings(); };
  $('#sForget').onclick = async () => {
    if (!confirm('Erase everything she remembers about you and herself? This cannot be undone.')) return;
    const { freshMemory } = await import('./store.js');
    store.data = freshMemory();
    life.s = new Life().s;
    store.data.life = life.s;
    store.save(true);
    ui.toast('She doesn\'t remember you now.');
  };
}

// --- start -------------------------------------------------------------------------------------------------
async function wake() {
  $('#wake').hidden = true;
  $('#progress').hidden = false;
  const msg = (t) => { $('#startmsg').textContent = t; };
  try {
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    await ctx.resume();
    const status = await fetch('/api/status').then(r => r.json()).catch(() => null);
    if (!status) throw new Error('The local server isn\'t answering. Start it with: python serve.py');
    if (!status.key) msg('No Venice key on this phone yet: she can\'t think or talk until venice_key.txt is next to serve.py.');
    rig = new Rig($('#gl'), 'rig/');
    await rig.load(f => { $('#progress i').style.width = Math.round(f * 100) + '%'; });
    rig.setView(VIEWS[settings.framing], true);
    store = new Store();
    await store.load();
    life = new Life(store.data.life);
    store.data.life = life.s;
    life.tick();
    body = new Body(rig);
    body.setAsleep(life.s.asleep);
    voice = new Voice(ctx, { engine: settings.engine, voice: settings.voice, speed: settings.speed });
    voice.onError = (e) => ui.error('Her voice: ' + e.message);
    ears = new Ears(ctx, { where: settings.ears });
    try { await ears.start(); ears.setOn(settings.listen); }
    catch (e) { ears = null; ui.toast('No mic: she can\'t hear you. You can still text her.', 6000); }
    const persona = await fetch('persona/taylor.md').then(r => r.text());
    if (settings.camera) eyes = await startEyes();
    mind = new Mind({ store, life, voice, body, eyes, ears, ui, settings, persona });
    wireSenses();
    $('#start').hidden = true;
    $('#hud').hidden = false;
    $('#builder').hidden = !settings.builder;
    try { await navigator.wakeLock?.request('screen'); } catch (e) {}
    loop();
    // while the app is in the background her day still passes, but she doesn't start talking to an empty room
    setInterval(() => { if (document.visibilityState === 'visible') mind.tick(); else life.tick(); setState(); if (settings.builder) renderBuilder(); }, 1000);
    if (!life.s.asleep) {
      const away = store.data.stats.lastHeard ? Date.now() - store.data.stats.lastHeard : null;
      mind.turn(`[They just opened you up on their phone: you can see and hear them again.${away ? ` Last time they talked to you was ${Math.round(away / 60000)} min ago.` : ' This is the first time you two have ever talked.'}]`);
    }
  } catch (e) {
    console.error(e);
    msg(String(e.message || e));
    $('#wake').hidden = false;
    $('#progress').hidden = true;
  }
}

async function startEyes() {
  try {
    const { Eyes } = await import('./eyes.js');
    const e = new Eyes($('#cam'));
    await e.start();
    return e;
  } catch (err) {
    console.warn('camera', err);
    ui.toast('Camera off: she can\'t see you.', 5000);
    $('#camBtn').setAttribute('aria-pressed', 'false');
    return null;
  }
}

const SEEN = { arrived: 'they just showed up', left: 'they left the camera', smiling: 'they\'re smiling', 'looking away': 'they\'re looking away',
  'looking at you': 'they\'re looking at you', 'eyes closed': 'their eyes are closed' };

function wireSenses() {
  if (ears) {
    ears.onStart = () => {
      if (voice.speaking || mind.busy) mind.interrupt();
      body.setListening(true);
    };
    ears.onCancel = () => { body.setListening(false); mind.falseAlarm(); };
    ears.onText = (text) => { body.setListening(false); ui.heard(text); mind.hear(text, 'say'); };
    const dot = $('#mic .dot');
    ears.onLevel = (db) => {
      const v = Math.max(0, Math.min(1, (db - ears.floor - 6) / 24));
      dot.style.opacity = ears.on ? v : 0;
      dot.style.transform = `scale(${0.85 + v * 0.2})`;
    };
  }
  if (eyes) eyes.onChange = (what) => mind.perceive(SEEN[what] || what);
  $('#bar').onsubmit = (ev) => {
    ev.preventDefault();
    const t = $('#text').value.trim();
    if (!t) return;
    $('#text').value = '';
    if (voice.speaking || mind.busy) mind.interrupt();
    ui.heard(t);
    mind.hear(t, 'type');
  };
  $('#mic').onclick = () => {
    if (!ears) return ui.toast('No mic permission. Allow it in Chrome\'s site settings and reload.');
    settings.listen = !settings.listen;
    ears.setOn(settings.listen);
    $('#mic').setAttribute('aria-pressed', String(settings.listen));
    ui.toast(settings.listen ? 'She can hear you.' : 'Mic off. She can\'t hear you.');
    saveSettings();
  };
  $('#mic').setAttribute('aria-pressed', String(!!ears && settings.listen));
  $('#camBtn').onclick = async () => {
    settings.camera = !settings.camera;
    saveSettings();
    if (settings.camera) { eyes = await startEyes(); mind.eyes = eyes; if (eyes) eyes.onChange = (w) => mind.perceive(SEEN[w] || w); }
    else if (eyes) { eyes.stop(); eyes = null; mind.eyes = null; }
    $('#camBtn').setAttribute('aria-pressed', String(!!eyes));
  };
  $('#camBtn').setAttribute('aria-pressed', String(!!eyes));
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') { ctx.resume(); store.save(); }
    else store.save(true);
  });
}

let last = performance.now();
function loop() {
  const now = performance.now();
  const dt = (now - last) / 1000;
  last = now;
  const m = voice.mouth(now);
  if (ears) ears.herSpeaking = voice.speaking;
  body.update(dt, { mouth: m, face: eyes ? eyes.face : null });
  rig.draw(dt);
  requestAnimationFrame(loop);
}

initSettings();
$('#wake').onclick = wake;
