"""Smoke test: ZONOS3-Mini through its local server (start z3_serve.sh first). OUR clip as the voice; never a default voice.
Tests: raw-reference clone; reference + hidden-space controls; embedding mode + controls (+ controls_cfg_scale)."""
import base64, json, time, urllib.request, urllib.error, subprocess
from smk import Res, REF, LINE, OUT
r = Res('z3')
U = 'http://127.0.0.1:1919'
ctl = json.load(urllib.request.urlopen(U + '/v2/controls', timeout=30))
names = set()
def walk(x, pre=''):
    if isinstance(x, dict):
        for k, v in x.items():
            walk(v, f'{pre}.{k}' if pre else k)
    elif isinstance(x, list):
        for v in x: walk(v, pre)
# collect "<set>.<direction>" names robustly from the controls document
txt = json.dumps(ctl)
sets = ctl.get('sets', ctl) if isinstance(ctl, dict) else {}
try:
    for s in (sets if isinstance(sets, list) else sets.values() if isinstance(sets, dict) else []):
        sid = s.get('id') or s.get('name'); dirs = s.get('directions', [])
        for d in (dirs if isinstance(dirs, list) else dirs.keys()):
            did = d.get('id') or d.get('name') if isinstance(d, dict) else d
            names.add(f'{sid}.{did}')
except Exception as e:
    r.note(f'control parse: {e!r}')
r.note(f'{len(names)} control names, e.g. {sorted(names)[:40]}')
want = {'emotions.happy': 2.5, 'mood.arousal': 2.0, 'expressive.expressive': 4.0, 'delivery.conversational': 2.0}
controls = {k: v for k, v in want.items() if not names or k in names}
r.note(f'controls used: {controls}')
b64 = base64.b64encode(open(REF, 'rb').read()).decode()

def gen(tag, body, call):
    body = {'text': LINE, 'language': 'en_us', 'stream': False, 'format': 'wav', 'seed': 7, **body}
    t = time.time()
    try:
        req = urllib.request.Request(U + '/v2/generate', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = resp.read(); hdr = dict(resp.headers)
        dt = round(time.time() - t, 2)
        out = f'{OUT}/z3_{tag}.wav'; open(out, 'wb').write(data)
        import soundfile as sf
        info = sf.info(out)
        vram = subprocess.check_output(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits']).decode().strip()
        r.add(tag, ok=True, gen_s=dt, audio_s=round(info.duration, 2), rtf=round(dt / info.duration, 3), sr=info.samplerate,
              out=out, nvsmi_mb_server=vram, seed=hdr.get('X-Seed'), decoder=hdr.get('X-Decoder'), call=call,
              body={k: (v if k != 'speaker_audio_base64' else '<REF b64>') for k, v in body.items()})
    except urllib.error.HTTPError as e:
        r.add(tag, ok=False, error=f'HTTP {e.code} {e.read().decode(errors="replace")[:400]}')
    except Exception as e:
        r.add(tag, ok=False, error=repr(e)[:400])

gen('ref_plain', {'speaker_audio_base64': b64}, "POST /v2/generate {text, speaker_audio_base64, stream:false, format:'wav', seed}")
gen('ref_plain_warm', {'speaker_audio_base64': b64, 'seed': 8}, 'same, second call (warm timing)')
gen('ref_controls', {'speaker_audio_base64': b64, 'controls': {k: v for k, v in controls.items()}},
    "POST /v2/generate {..., speaker_audio_base64, controls:{'emotions.happy':2.5, ...}}  # hidden-space sets only in reference mode")
gen('emb_controls', {'speaker_audio_base64': b64, 'speaker_mode': 'embedding', 'controls': controls, 'controls_cfg_scale': 1.5},
    "POST /v2/generate {..., speaker_audio_base64, speaker_mode:'embedding', controls, controls_cfg_scale:1.5}")
# speaker cache: POST /v2/speakers with our clip (session-scoped), to get a reusable speaker id
try:
    req = urllib.request.Request(U + '/v2/speakers', data=json.dumps({'audio_base64': b64, 'name': 'ours_ref'}).encode(),
                                 headers={'Content-Type': 'application/json', 'X-TTS-Session-ID': 'voice7'})
    r.add('speaker_cache', ok=True, resp=urllib.request.urlopen(req, timeout=120).read().decode()[:400])
except urllib.error.HTTPError as e:
    r.add('speaker_cache', ok=False, error=f'HTTP {e.code} {e.read().decode(errors="replace")[:300]}')
except Exception as e:
    r.add('speaker_cache', ok=False, error=repr(e)[:300])
print('SMOKE-Z3-DONE', flush=True)
