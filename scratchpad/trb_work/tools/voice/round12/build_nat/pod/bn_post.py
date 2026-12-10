"""build_nat post tools (help venv).
prep SUB COND KEEPS SHIFT_ST : every 48 kHz take in build_nat/SUB/COND -> 24 kHz (soxr vhq) under build_nat/p24/SUB/COND/<label>/
     label 'raw' = keep 1.0 and no shift (plain resample, no WORLD); 'k060' = WORLD melody flattening keeping 60 % of each
     voiced frame's log-F0 deviation from the line median (flat12.flatten mode 'all', harvest 60-500 Hz, 5 ms; envelope and
     aperiodicity untouched, RMS matched); '_m15' suffix = plus a WORLD pitch shift of -1.5 st (formants untouched).
     SHIFT_ST 'auto' (used for the build): a take whose WORLD median F0 is above AUTO_HI (160 Hz) gets a light WORLD pitch
     shift toward AUTO_TARGET (150 Hz), capped at AUTO_CAP (-3 st); takes at or below 160 Hz get none. Labels stay
     'raw', 'k070', ...: 'raw' is then a plain resample when no shift is needed, else WORLD keep 1.0 + the shift.
     One WORLD analysis per take, one synthesis per label. CPU pool (NPROC).
measure NAME DIR [DIR ...] : per file: ASR WER (large ASR model, round-11 dialect normaliser), Praat F0 median / ranges,
     round-11 artifact proxies (acoustics12: micro-jitter cents, jitter %, shimmer %, HNR, CPPS, 4-8 kHz rel 0-4 kHz,
     clicks, pauses), liveliness (voice7 blandness meter), edge silence, clip runs, pitch-jump (warble) rate,
     speaker embeddings (ECAPA, WavLM-SV) and their cosine to her 69-clip centroid (info; gate 1 = sv12.py).
     Writes build_nat/res/m_NAME.json (cached by path + mtime)."""
import glob, json, os, re, sys, time
sys.path.insert(0, '/workspace/taylor/voice12/build_nat/scripts')
from bn12 import *
import numpy as np, soundfile as sf
from multiprocessing import Pool


def label_of(keep, shift):
    if keep >= 0.999 and abs(shift) < 1e-6: return 'raw'
    s = f'k{int(round(keep * 100)):03d}'
    if abs(shift) > 1e-6: s += f"_{'m' if shift < 0 else 'p'}{int(round(abs(shift) * 10)):02d}"
    return s


def to24(src):
    x, sr = sf.read(src, dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    if sr != 24000:
        import librosa; x = librosa.resample(x, orig_sr=sr, target_sr=24000, res_type='soxr_vhq')
    return x


AUTO_HI, AUTO_TARGET, AUTO_CAP = float(os.environ.get('AUTO_HI', '160')), float(os.environ.get('AUTO_TARGET', '150')), -3.0   # env override for the 'lo' G variant


def world_an(x, fs):
    import pyworld as pw
    x = np.ascontiguousarray(x)
    f0, t = pw.harvest(x, fs, f0_floor=60.0, f0_ceil=500.0, frame_period=5.0)
    return f0, pw.cheaptrick(x, f0, t, fs), pw.d4c(x, f0, t, fs)


def world_multi(x, fs, keeps, shift, an=None):
    import pyworld as pw
    x = np.ascontiguousarray(x)
    f0, sp, ap = an if an is not None else world_an(x, fs)
    v = f0 > 0; lf = np.log2(np.where(v, f0, 1.0)); med = float(np.median(lf[v]))
    outs = {}
    for k in keeps:
        lf2 = lf.copy(); lf2[v] = med + k * (lf[v] - med) + shift / 12.0
        y = pw.synthesize(np.ascontiguousarray(np.where(v, 2.0 ** lf2, 0.0)), sp, ap, fs, frame_period=5.0)[:len(x)]
        if len(y) < len(x): y = np.pad(y, (0, len(x) - len(y)))
        rx, ry = np.sqrt(np.mean(x ** 2)), np.sqrt(np.mean(y ** 2))
        if ry > 0: y = y * (rx / ry)
        pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
        outs[k] = y
    return outs, round(2 ** med, 1)


def prep_one(a):
    src, base, keeps, shift = a
    name = os.path.basename(src); x = to24(src); info = {}
    an = world_an(x, 24000); v = an[0] > 0; med = float(np.median(an[0][v])); info['world_median_hz_in'] = round(med, 1)
    if shift == 'auto':
        shift = max(AUTO_CAP, 12 * np.log2(AUTO_TARGET / med)) if med > AUTO_HI else 0.0
        info['auto_shift_st'] = round(float(shift), 2)
    shift = float(shift)
    for k in keeps:
        lab = label_of(k, 0.0 if 'auto_shift_st' in info else shift); os.makedirs(f'{base}/{lab}', exist_ok=True)
    def lab(k): return label_of(k, 0.0 if 'auto_shift_st' in info else shift)
    wk = []
    for k in keeps:
        if k >= 0.999 and abs(shift) < 1e-6:
            sf.write(f'{base}/{lab(k)}/{name}', x.astype(np.float32), 24000, subtype='PCM_16'); info[lab(k)] = 'plain resample'
        else:
            wk.append(k)
    if wk:
        outs, _ = world_multi(x, 24000, wk, shift, an)
        for k, y in outs.items():
            sf.write(f'{base}/{lab(k)}/{name}', y.astype(np.float32), 24000, subtype='PCM_16')
            info[lab(k)] = f'WORLD keep {k} shift {round(shift, 2)} st'
    return name, info


# ---------------- measurement ----------------
def silence_edges(w, sr):
    fr = int(0.02 * sr); n = len(w) // fr
    if n < 3: return 0, 0
    e = 10 * np.log10(np.mean(w[:n * fr].reshape(n, fr) ** 2, 1) + 1e-10)
    idx = np.where(e > max(e.max() - 40, -55))[0]
    if not len(idx): return n * 0.02, n * 0.02
    return idx[0] * 0.02, (n - 1 - idx[-1]) * 0.02


def clip_runs(w):
    pk = float(np.abs(w).max()) if len(w) else 0.0
    if pk <= 0: return 0
    hi = np.abs(w) >= 0.95 * pk
    same = np.concatenate([[False], (w[1:] == w[:-1]) & hi[1:] & hi[:-1]])
    d = np.diff(np.concatenate([[0], same.astype(int), [0]]))
    s, e = np.where(d == 1)[0], np.where(d == -1)[0]
    return int(((e - s) >= 2).sum())


def cpu_measure(p):
    sys.path.insert(1, '/workspace/taylor/voice10/build_blend/scripts')
    import parselmouth, blandness as BL, acoustics12 as AC
    from flat12 import f0_stats
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    o = {'dur': round(len(w) / sr, 2)}
    o.update({('pr_' + k): v for k, v in f0_stats(p).items()})
    snd = parselmouth.Sound(p)
    try:
        rep = BL.voice_report('x', [snd]); ls = rep['lines'][0] if rep.get('lines') else {}
        lv = rep.get('liveliness', 0.0); o['live'] = round(lv, 1) if np.isfinite(lv) else 0.0
        o['max_pause'] = round(max(ls.get('pause_s', [0]) or [0]), 2)
    except Exception as e:
        o['live'] = 0.0; o['max_pause'] = 0.0; o['bl_err'] = str(e)[:100]
    t, f0 = BL.pitch_track(snd)
    if t is None: o['jump'] = 1.0
    else:
        st = 12 * np.log2(np.maximum(f0, 1) / 100.0); v = f0 > 0; pairs = v[1:] & v[:-1]
        o['jump'] = round(float((np.abs(np.diff(st))[pairs] > 1.5).mean()), 4) if pairs.sum() >= 10 else 1.0
    o['lead'], o['trail'] = [round(v, 2) for v in silence_edges(w, sr)]
    o['clip_runs'] = clip_runs(w)
    try:
        a = AC.measure(p)
        for k in ('f0_median_hz', 'f0_range_st_p10_p90', 'f0_micro_jitter_cents_median', 'f0_mod_4_12hz_share', 'jitter_local_pct',
                  'shimmer_local_pct', 'hnr_db_mean', 'cpps_db', 'hiband_4_8k_rel_0_4k_db_voiced', 'flatness_4_8k_voiced', 'clicks',
                  'longest_internal_pause_s', 'f0_jumps_over_200c_per_s'):
            o[k] = a.get(k)
    except Exception as e:
        o['ac_err'] = str(e)[:120]
    return p, o


SUB = [(r"\bin'(?=\s|$)", 'in'), (r"(\w)in'(?=\s|$)", r'\1ing'), (r'\bya\b', 'you'), (r'\bye\b', 'you'), (r'\byer\b', 'your'),
       (r"'em\b", 'them'), (r"\b'?til+\b", 'until'), (r'\bon+n\b', 'on'), (r'\bwelp\b', 'well'),
       (r'\bgotta\b', 'got to'), (r'\bwanna\b', 'want to'), (r'\bgonna\b', 'going to'), (r'\bfixin\b', 'fixing'),
       (r'\bok\b', 'okay'), (r'\bain\'t\b', 'aint'), (r'\byall\b', "y'all"), (r'\bya all\b', "y'all"), (r'\byou all\b', "y'all"),
       (r'\blookin\b', 'looking'), (r'\blooking is\b', "looking's"), (r'\banswer is\b', "answer's")]


def norm(t):   # screen11m.py norm(), unchanged
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', t.lower())
    t = t.replace('’', "'").replace('-', ' ')
    t = re.sub(r"[^a-z0-9' ]", ' ', t)
    t = ' ' + re.sub(r'\s+', ' ', t).strip() + ' '
    for a, b in SUB: t = re.sub(a, b, t)
    t = re.sub(r"(?<!\w)'|'(?!\w)", ' ', t)
    return ' '.join(w for w in t.split() if not re.fullmatch(r'(ha)+|ah+|oh+h|hm+|mm+|uh+|um+|hah+', w))


def line_of(p): return int(re.search(r'/l(\d+)(_t\d+)?\.wav$', p).group(1))


if __name__ == '__main__':
    t0 = time.time(); cmd = sys.argv[1]
    if cmd == 'prep':
        sub, c, keeps, shift = sys.argv[2], sys.argv[3], [float(k) for k in sys.argv[4].split(',')], sys.argv[5]
        shift = shift if shift == 'auto' else float(shift)
        srcs = sorted(glob.glob(f'{BN}/{sub}/{c}/l*_t*.wav')); base = f'{BN}/p24/{sub}/{c}' + os.environ.get('P24TAG', '')
        with Pool(min(int(os.environ.get("NPROC", "8")), len(srcs))) as pool:
            r = dict(pool.map(prep_one, [(s, base, keeps, shift) for s in srcs]))
        labs = [label_of(k, 0.0 if shift == 'auto' else shift) for k in keeps]
        json.dump({'sub': sub, 'cond': c, 'keeps': keeps, 'shift_st': shift, 'auto': {'hi_hz': AUTO_HI, 'target_hz': AUTO_TARGET, 'cap_st': AUTO_CAP},
                   'labels': labs, 'files': r}, open(f'{base}/prep_{"_".join(labs)}.json', 'w'), indent=1)
        print('PREP-DONE', sub, c, len(srcs), labs, round(time.time() - t0), flush=True)
    elif cmd == 'measure':
        name = sys.argv[2]; dirs = sys.argv[3:]
        files = sorted(f for d in dirs for f in glob.glob(f'{d}/l*.wav') if re.search(r'/l\d+(_t\d+)?\.wav$', f))
        GL = os.environ.get('GPU_LABELS', 'raw')   # ASR + speaker embeddings only for these label dirs ('all' = every file)
        gpu_ok = lambda f: GL == 'all' or os.path.basename(os.path.dirname(f)) in GL.split(',')
        out = f'{BN}/res/m_{name}.json'; os.makedirs(f'{BN}/res', exist_ok=True)
        M = json.load(open(out)) if os.path.exists(out) else {}
        todo = [f for f in files if not (f in M and abs(M[f].get('mtime', 0) - os.path.getmtime(f)) < 1e-3)]
        print('measure', len(files), 'todo', len(todo), flush=True)
        if todo:
            with Pool(min(int(os.environ.get("NPROC", "8")), len(todo))) as pool:
                cpu = dict(pool.map(cpu_measure, todo))
            print('cpu done', round(time.time() - t0), flush=True)
            from faster_whisper import WhisperModel
            import jiwer
            asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
            sys.path.insert(0, '/workspace/taylor/voice10/tools')
            from svemb import embed
            E = {}
            z = np.load(f'{V10}/strangers/emb_cache.npz')
            for i, k in enumerate(z['keys']): E[str(k)] = {'ecapa': z['ecapa'][i], 'wavlm': z['wavlm'][i]}
            her = {'ecapa': [], 'wavlm': []}
            for p in HER_WAVS:
                e = E.get(f'{p}|{int(os.path.getmtime(p))}') or embed(p)
                for m in her: her[m].append(e[m])
            hc = {m: np.mean(her[m], 0) / np.linalg.norm(np.mean(her[m], 0)) for m in her}
            for n_done, f in enumerate(todo):
                o = cpu[f]; i = line_of(f)
                o['line'] = i; o['mtime'] = os.path.getmtime(f); M[f] = o
                if not gpu_ok(f): continue
                segs, _ = asr.transcribe(f, language='en', beam_size=5)
                hyp = ' '.join(s.text.strip() for s in segs)
                o['asr'] = hyp; o['wer'] = round(jiwer.wer(norm(LINES[i]), norm(hyp)), 3) if norm(hyp) else 1.0
                e = embed(f)
                for m in hc:
                    v = np.asarray(e[m], dtype=np.float64); o[f'{m}_her1'] = round(float(np.dot(v / np.linalg.norm(v), hc[m])), 4)
                o['ecapa_vec'] = [round(float(a), 5) for a in np.asarray(e['ecapa']).reshape(-1)]
                if n_done % 20 == 19: json.dump(M, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out)
            json.dump(M, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out)
        print('MEASURE-DONE', name, len(files), round(time.time() - t0), flush=True)
