"""Cheap CPU pre-screen for Southern US features in GLOBE_V2 speakers (only decides what goes to the paid judge).
venv/bin/python -I tools/prescreen.py <dl_dir> <out_dir> <spk> [<spk> ...]
Per speaker: picks clips whose transcripts hold PRICE / PEN / PIN words (up to MAXS s), joins them at 16 kHz,
gets word times from faster-whisper base.en, and tracks formants and pitch with Praat (parselmouth).
- PRICE (/aI/ before a voiced sound or word-final): dF2 = rise of F2 after the nucleus. Southern [a:] gives a small rise.
- pin/pen: F1 at the vowel of PEN words (E + nasal) minus F1 of PIN words (I + nasal). Merged speakers give about 0.
- Pitch spread (semitone SD, P10-P90 range) as a rough liveliness hint.
Writes <out_dir>/<spk>.json."""
import sys, os, json, re
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
import parselmouth
from faster_whisper import WhisperModel

MAXS = float(os.environ.get('MAXS', '150'))
W = lambda s: set(s.split())
PRICE = W('''i i'm i'll i've i'd my by why buy bye eye eyes time times find finds mind minds kind kinds behind side sides tried
cried died while smile smiled fine line lines lined mine mines nine die dies lie lies high highly five alive arrive arrived wide
widely child mild wild ride rides rise rises size wise prize shine shy try tries dry fly flies sky tide hide guide inside beside
reply replied deny denied surprise surprised iron tired fire fires wire hire desire admire drive drives survive thrive knives climb
climbed design designed sign signs signed align wine spine pine dine crime crimes prime rhyme lime dime tribe tribes bride pride
slide provide provided decide decided divide divided mile miles style styles tile pile file files aisle guy guys tie pie sigh
myself primary island islands silent title titles final finally''')
PEN = W('''when then ten men them send sends sent spent went end ends ended bend lend tend tends pen pens hen den gem friend friends
spend sense tense fence cent cents rent lens many any empty twenty plenty gentle center centre enter entered entry temple tennis
dentist general generally generation century census member members memory temperature enemy energy engine attention mention
mentioned sentence sentences seventy cents defend depend independent''')
PIN = W('''in him win wins been thin tin pin pins sin kin inn skin twin chin grin spin since mint hint print prints limb swim slim
dim rim jim tim kim prince into interest interesting internet industry india indian winter window windows dinner minister
cinema simple symbol limit limited begin within kingdom? sing? thing?'''.replace('?', ''))
PIN -= W('kingdom sing thing')


def toks_of(t):
    return re.findall(r"[a-z']+", t.lower())


def word_nucleus(fm, pitch, s, e, fmax_f1=1200):
    ts = np.arange(s, e, 0.005)
    f1 = np.array([fm.get_value_at_time(1, t) for t in ts]); f2 = np.array([fm.get_value_at_time(2, t) for t in ts])
    f0 = np.array([pitch.get_value_at_time(t) for t in ts])
    ok = ~np.isnan(f0) & ~np.isnan(f2) & ~np.isnan(f1) & (f1 < fmax_f1)
    idx = np.where(ok)[0]
    return ts, f1, f2, idx


def analyse(spk, DL, model):
    meta = json.load(open(f'{DL}/{spk}/meta.json'))
    clips = meta['clips']
    def score(c):
        w = toks_of(c['transcript'])
        return 2 * sum(x in PRICE for x in w) + sum(x in PEN for x in w) + sum(x in PIN for x in w)
    order = sorted(clips, key=lambda c: -score(c))
    pick, tot = [], 0.0
    for c in order:
        if score(c) == 0 and tot > 60: break
        if tot >= MAXS: break
        pick.append(c); tot += c['duration']
    sr = 16000; gap = np.zeros(int(0.3 * sr), np.float32); parts = []; spans = []; pos = 0
    for c in pick:
        a, r = sf.read(f"{DL}/{spk}/{c['file']}", dtype='float32')
        if a.ndim > 1: a = a.mean(1)
        a = resample_poly(a, 160, 441).astype(np.float32) if r == 44100 else resample_poly(a, sr, r).astype(np.float32)
        spans.append((pos / sr, (pos + len(a)) / sr, c['file'])); parts += [a, gap]; pos += len(a) + len(gap)
    x = np.concatenate(parts)
    segs, _ = model.transcribe(x, beam_size=1, word_timestamps=True, vad_filter=False, language='en',
                               condition_on_previous_text=False)
    words = [(re.sub(r"[^a-z']", '', w.word.lower()), w.start, w.end) for s in segs for w in s.words]
    snd = parselmouth.Sound(x.astype(np.float64), sampling_frequency=sr)
    fm = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500)
    pitch = snd.to_pitch(time_step=0.005, pitch_floor=110, pitch_ceiling=500)
    price, pen, pin = [], [], []
    for wd, s, e in words:
        if e - s < 0.06 or e - s > 0.9: continue
        if wd in PRICE:
            ts, f1, f2, idx = word_nucleus(fm, pitch, s, e)
            if len(idx) < 8: continue
            v1, v2 = f1[idx], f2[idx]
            k = int(np.argmax(v1[: max(2, int(0.7 * len(idx)))]))
            nuc2 = float(np.median(v2[max(0, k - 2): k + 3])); nuc1 = float(np.median(v1[max(0, k - 2): k + 3]))
            after2 = v2[k + 1:]
            if len(after2) < 4 or nuc1 < 550: continue
            price.append({'w': wd, 't': round(s, 2), 'dF2': round(float(np.percentile(after2, 85) - nuc2)), 'F1n': round(nuc1),
                          'F2n': round(nuc2)})
        elif wd in PEN or wd in PIN:
            ts, f1, f2, idx = word_nucleus(fm, pitch, s, e, 1100)
            if len(idx) < 5: continue
            v1, v2 = f1[idx], f2[idx]
            head = v1[: max(3, int(0.7 * len(idx)))]
            sel = head >= np.percentile(head, 75)
            d = {'w': wd, 't': round(s, 2), 'F1': round(float(np.median(head[sel]))),
                 'F2': round(float(np.median(v2[: len(head)][sel])))}
            (pen if wd in PEN else pin).append(d)
    f0 = pitch.selected_array['frequency']; f0 = f0[f0 > 0]
    st = 12 * np.log2(f0 / np.median(f0)) if len(f0) else np.array([0.0])
    dF2 = np.array([t['dF2'] for t in price]) if price else None
    res = {'spk': spk, 'sec_used': round(tot, 1), 'n_clips_used': len(pick), 'n_words': len(words),
           'price_n': len(price), 'price_median_dF2': round(float(np.median(dF2))) if dF2 is not None else None,
           'price_share_flat': round(float(np.mean(dF2 < 300)), 3) if dF2 is not None else None,
           'pen_n': len(pen), 'pin_n': len(pin),
           'pen_minus_pin_F1': round(float(np.median([t['F1'] for t in pen]) - np.median([t['F1'] for t in pin])))
           if len(pen) >= 3 and len(pin) >= 3 else None,
           'f0_median': round(float(np.median(f0)), 1) if len(f0) else None,
           'f0_sd_st': round(float(np.std(st)), 2), 'f0_range_st': round(float(np.percentile(st, 90) - np.percentile(st, 10)), 2)}
    return res, {'price': price, 'pen': pen, 'pin': pin, 'clips': [s[2] for s in spans]}


if __name__ == '__main__':
    DL, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
    model = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=int(os.environ.get('THREADS', '2')))
    for spk in sys.argv[3:]:
        if os.path.exists(f'{OUT}/{spk}.json'): continue
        try:
            res, tok = analyse(spk, DL, model)
        except Exception as e:
            res, tok = {'spk': spk, 'error': str(e)[:200]}, {}
        json.dump({'summary': res, 'tokens': tok}, open(f'{OUT}/{spk}.json', 'w'), indent=1)
        print(json.dumps(res), flush=True)
