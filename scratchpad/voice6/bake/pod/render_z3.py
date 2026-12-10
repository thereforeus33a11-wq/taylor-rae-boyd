"""ZONOS3-Mini arms through the local server (z3_serve.sh). DRAFT, not yet run.
Usage: run.sh chk render_z3.py Z1,Z2[,Zi]        (an HTTP client: any env with numpy + soundfile works)
       Z3_MODE=ref run.sh chk render_z3.py Z1,Z2  (fallback without the server: python -m zonos3.reference per take)
  Z1  reference mode (the server default): speaker_audio = refs/<drive>.wav (our mood reference), hidden-space
      controls drives[<drive>].z3 (raw/embedding-space sets are refused in this mode, so they are dropped)
  Z2  embedding mode: speaker_audio = design/master.wav, speaker_mode "embedding", controls z3 + z2_extra
      (pitch.pitch_range +1, raw), controls_cfg_scale 1.5
  Zi  Z2 + the IPA accent groups (variants.zonos_ipa, U+E000 ... U+E001; PRICE -> aː, PIN/PEN ɛ -> ɪ); needs
      phoneme_tokens in /v2/capabilities (the release text rows load by default)
Steer-then-hold stays at the bundle default (onset 4 s, ramp 1 s, hold 0.35). Word-emphasis spans are OFF by default
(Z3_SPANS=1 turns them on): the emphasis set was fitted on Expresso (CC BY-NC 4.0).
Provenance: every set used is written to z3/z3_sets.json with its manifest's corpora; sets fitted on NC corpora (EARS,
Expresso) are flagged there. 3 takes per line; seed = arms[arm] + 10*line + take (sent as "seed")."""
import base64, glob, json, os, subprocess, sys, time, urllib.error, urllib.request
import numpy as np, soundfile as sf
from common_alive import R, L10, DRIVE, DRIVES, MASTER, arm_seed, save, take_path, log_meta, todo, line_text, ref_wav

URL = 'http://127.0.0.1:1919'
REPO = '/root/tl/ZONOS3-Mini'
Z = f'{R}/z3'; os.makedirs(Z, exist_ok=True)
MODE = os.environ.get('Z3_MODE', 'http')
SPANS = os.environ.get('Z3_SPANS', '0') == '1'
ALIAS = {'serene': ['calm', 'content', 'relieved'], 'happy': ['amusement', 'joy'], 'angry': ['anger', 'annoyed'],
         'loud': ['loudness'], 'conversational': ['spontaneous']}
NC_WORDS = ('ears', 'expresso', 'cc by-nc', 'cc-by-nc', 'non-commercial', 'noncommercial')


def get(path):
    return json.load(urllib.request.urlopen(URL + path, timeout=30))


def sets_index(ctl):
    """{set: {'space': str, 'dirs': [names]}} from GET /v2/controls (shape checked loosely)."""
    out = {}
    sets = ctl.get('sets', ctl)
    items = sets.items() if isinstance(sets, dict) else [(s.get('name') or s.get('id'), s) for s in sets if isinstance(s, dict)]
    for name, s in items:
        if not isinstance(s, dict): continue
        dirs = s.get('directions') or s.get('controls') or []
        names = list(dirs.keys()) if isinstance(dirs, dict) else [d.get('name') if isinstance(d, dict) else d for d in dirs]
        out[name] = {'space': s.get('space', '?'), 'dirs': [n for n in names if n]}
    return out


def resolve(wanted, idx, embedding):
    got, notes = {}, []
    for key, dose in wanted.items():
        st, _, dr = key.partition('.')
        cands = [(st, dr)] + [(st, a) for a in ALIAS.get(dr, [])] + [(s2, d2) for s2, v in idx.items() for d2 in v['dirs']
                                                                       if d2 in [dr] + ALIAS.get(dr, [])]
        hit = next(((s2, d2) for s2, d2 in cands if s2 in idx and d2 in idx[s2]['dirs']), None)
        if not hit: notes.append(f'{key}: not served, dropped'); continue
        if idx[hit[0]]['space'] == 'raw' and not embedding:
            notes.append(f'{key}: raw set, refused in reference mode, dropped'); continue
        got[f'{hit[0]}.{hit[1]}'] = dose
        if f'{hit[0]}.{hit[1]}' != key: notes.append(f'{key} -> {hit[0]}.{hit[1]}')
    return got, notes


def bundle_map():
    """{set name: set directory} from the served bundle file (STEER_BUNDLE or the studio default)."""
    out = {}
    for bf in [os.environ.get('STEER_BUNDLE', '')] + glob.glob(f'{REPO}/assets/steering/studio_bundle*.json'):
        if not bf or not os.path.exists(bf): continue
        def walk(x, key=None):
            if isinstance(x, dict):
                name = next((x[k] for k in ('name', 'id', 'set') if isinstance(x.get(k), str)), key)
                path = next((x[k] for k in ('path', 'dir', 'directory', 'set_dir') if isinstance(x.get(k), str)), None)
                if name and path: out.setdefault(name, os.path.normpath(os.path.join(os.path.dirname(bf), path)))
                for k2, v in x.items(): walk(v, k2)
            elif isinstance(x, list):
                for v in x: walk(v, key)
            elif isinstance(x, str) and key and ('/' in x or x.endswith('_x10')):
                out.setdefault(key, os.path.normpath(os.path.join(os.path.dirname(bf), x)))
        try: walk(json.load(open(bf)))
        except Exception as e: print('bundle parse failed', bf, e, flush=True)
        break
    return out


def provenance(used_sets):
    """Each used set's manifest.json (found through the bundle) and what it says about its data."""
    bm, rec = bundle_map(), {}
    for st in sorted(used_sets):
        d = bm.get(st)
        mf = os.path.join(d, 'manifest.json') if d else None
        if not mf or not os.path.exists(mf):
            rec[st] = {'set_dir': d, 'manifest': None, 'flag': 'manifest not found: check by hand'}; continue
        man = json.load(open(mf))
        data = {k: v for k, v in man.items() if any(w in k.lower() for w in ('corp', 'data', 'source', 'licen', 'clips'))}
        text = json.dumps(man).lower()
        rec[st] = {'set_dir': d, 'manifest': mf, 'data': data, 'nc_flag': any(w in text for w in NC_WORDS)}
    return rec


def b64(path):
    return base64.b64encode(open(path, 'rb').read()).decode()


def post(body):
    r = urllib.request.Request(URL + '/v2/generate', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=600) as resp:
        raw, ctype = resp.read(), resp.headers.get('Content-Type', '')
    if raw[:4] == b'RIFF':
        import io; a, sr = sf.read(io.BytesIO(raw), dtype='float32'); return a, sr
    if 'json' in ctype: raise RuntimeError('JSON instead of audio: ' + raw[:300].decode(errors='replace'))
    return np.frombuffer(raw, dtype='<f4').copy(), 44100      # documented default: raw float32 LE PCM, 44.1 kHz mono


def via_reference(body, out):
    req = f'{Z}/req.json'
    json.dump(body, open(req, 'w'))
    env = dict(os.environ, UV_NO_SYNC='1')
    p = subprocess.run([f'{REPO}/.venv/bin/python', '-m', 'zonos3.reference', '--request', req, '-o', out, '--device', 'cuda'],
                       cwd=REPO, env=env, capture_output=True, text=True)
    if p.returncode: raise RuntimeError(p.stderr[-800:])
    return sf.read(out, dtype='float32')


t0 = time.time()
caps = get('/v2/capabilities') if MODE == 'http' else {}
ctl = get('/v2/controls') if MODE == 'http' else json.load(open(f'{Z}/controls.json')) if os.path.exists(f'{Z}/controls.json') else {}
json.dump(caps, open(f'{Z}/capabilities.json', 'w'), indent=1); json.dump(ctl, open(f'{Z}/controls.json', 'w'), indent=1)
idx = sets_index(ctl)
print('sets served:', {k: (v['space'], len(v['dirs'])) for k, v in idx.items()}, flush=True)
used = set()
for arm in sys.argv[1].split(','):
    if arm == 'Zi' and MODE == 'http' and not caps.get('phoneme_tokens'):
        print('Zi skipped: no phoneme_tokens in /v2/capabilities', flush=True); continue
    emb = arm in ('Z2', 'Zi')
    try:
        for i, k in todo(arm):
            d = DRIVE[i]; seed = arm_seed(arm, i, k); t1 = time.time()
            want = dict(DRIVES[d]['z3'], **(L10['z2_extra'] if emb else {}))
            ctrls, notes = resolve(want, idx, emb) if idx else (want, ['controls unchecked (no /v2/controls)'])
            spk = MASTER if emb else ref_wav(d)
            text = line_text(i, 'zonos_ipa' if arm == 'Zi' else None)
            body = {'text': text, 'language': 'en_us', 'stream': False, 'seed': seed, 'controls': ctrls,
                    'speaker_audio_base64': b64(spk)}
            if emb: body.update(speaker_mode='embedding', controls_cfg_scale=1.5)
            word = L10['z3_emphasis'].get(str(i))
            if SPANS and word and word in text:
                a = text.index(word); body['control_spans'] = [{'start': a, 'end': a + len(word), 'controls': {'emphasis_nv_nodur.emphasis': 4.0}}]
            out = take_path(arm, i, k)
            try:
                w, sr = post(body) if MODE == 'http' else via_reference(body, out)
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors='replace')[:400]
                print(f'{arm} l{i}_t{k}: HTTP {e.code} {msg}; retrying without cfg scale and spans', flush=True)
                body.pop('controls_cfg_scale', None); body.pop('control_spans', None); notes.append(f'retry after HTTP {e.code}: {msg[:120]}')
                w, sr = post(body)
            dur = save(out, w, sr)
            used |= {c.split('.')[0] for c in ctrls} | ({'emphasis_nv_nodur'} if 'control_spans' in body else set())
            log_meta(arm, f'l{i}_t{k}', {'model': 'Zyphra/ZONOS3-Mini (release LM, studio bundle)', 'mode': MODE,
                     'speaker_mode': 'embedding' if emb else 'reference', 'speaker_audio': spk, 'controls': ctrls,
                     'controls_cfg_scale': body.get('controls_cfg_scale', 1.0), 'control_spans': body.get('control_spans'),
                     'notes': notes, 'line': i, 'take': k, 'drive': d, 'text': text, 'seed': seed, 'sr': sr, 'dur': dur})
            print(arm, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), 's', '|'.join(notes), flush=True)
        print(arm, 'ARM-DONE', round(time.time() - t0), 's', flush=True)
    except Exception as e:
        print(f'{arm} FAILED: {str(e)[:600]}', flush=True)
json.dump(provenance(used), open(f'{Z}/z3_sets.json', 'w'), indent=1)
print('provenance written to z3/z3_sets.json for sets', sorted(used), flush=True)
print('Z3-DONE', flush=True)
