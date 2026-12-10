"""Measure and pick, on the pod (no network). DRAFT, not yet run.  Run with: run.sh chk screen.py <mode> ...
  design            every design/vd_*.wav: Whisper WER vs the design text, median F0, liveliness (blandness.py).
                    Pass = F0 175-225 Hz, WER <= 0.15, 5-16 s. Top 4 passing (at most 2 per description, livelier
                    first) -> design/top4/<draw>_l0.wav for the local J0 judge. Prints DESIGN-RETRY-NEEDED if < 2 pass, then DESIGN-SCREEN-DONE.
  pick <draw>       design/<draw>.wav -> design/master.wav. Impostors = up to 6 other passing draws (other descriptions
                    first): the same-voice test asks "closer to the master than to any impostor".
  refs              refs/<drive>_k*.wav (+ the master for sunny): 6-12 s, WER <= 0.20, same voice (cos >= 0.86 to the
                    master AND closer to it than to every impostor), F0 offset nearest the drive's target (semitones
                    vs the master), livelier wins ties for lively drives -> refs/<drive>.wav + refs/picks.json.
                    A drive with no passing draw falls back to its best same-voice draw, then to the master (flagged).
  takes <arm,...>   takes/<arm>/l<i>_t<k>.wav: per line keep the best take -> aud/<arm>_l<i>.wav, aud/<arm>.wav,
                    aud/<arm>.json. Gates: WER <= 0.25 (tags and laughs stripped), same voice (relative test).
                    Score among passers: -0.5*|F0 offset - target| + 0.05*liveliness (lively drives) or 0.02 (calm).
  pack <arm,...>    aud/<arm>_l*.wav -> dl/<arm>_l*.wav (24 kHz 16-bit mono) + dl/<tag>.tar for download."""
import glob, json, os, re, shutil, subprocess, sys, tarfile, time
import numpy as np, soundfile as sf, librosa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_alive import R, L10, LINES, DRIVE, DRIVES, DRIVE_ORDER, REF_TEXT, MASTER, write_audition
import blandness as B
from wern import wer_of

D = f'{R}/design'
_asr = _sv = _fe = None


def load16(p):
    a, sr = sf.read(p, dtype='float32', always_2d=True); a = a.mean(1)
    return librosa.resample(a, orig_sr=sr, target_sr=16000) if sr != 16000 else a


_times = {}


def asr(p):
    """Whisper large-v3 transcript; word start/end times are kept in _times[p] for the glitch check."""
    global _asr
    if _asr is None:
        from faster_whisper import WhisperModel
        _asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
    segs, _ = _asr.transcribe(load16(p), language='en', beam_size=5, word_timestamps=True)
    segs = list(segs)
    words = [w for s_ in segs for w in (s_.words or [])]
    _times[p] = (words[0].start, words[-1].end) if words else (None, None)
    return ' '.join(s_.text.strip() for s_ in segs)


def emb(p):
    global _sv, _fe
    import torch
    if _sv is None:
        from transformers import AutoFeatureExtractor, WavLMForXVector
        _fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
        _sv = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').cuda().eval()
    x = _fe(load16(p), sampling_rate=16000, return_tensors='pt').to('cuda')
    with torch.no_grad(): e = _sv(**x).embeddings[0]
    return (e / e.norm()).cpu().numpy()


STRIP = re.compile(r"\[[^\]]*\]|\((?:laughs?|laughing)\)|\b(?:ha(?:-ha)*|haha+)\b[!,.]?", re.I)


def wer(ref_text, p):
    hyp = asr(p)
    return round(wer_of(STRIP.sub(' ', ref_text), STRIP.sub(' ', hyp)), 3), hyp


def prosody(p):
    snd = B.parselmouth.Sound(p).convert_to_mono()
    r = B.voice_report('x', [snd])
    if 'error' in r: return {'f0': float('nan'), 'live': 0.0}
    return {'f0': round(r['agg']['f0_median_hz'], 1), 'live': round(r['liveliness'], 1),
            'f0_sd_st': round(r['agg'].get('f0_sd_st', float('nan')), 2)}


def st(a, b):
    return float(12 * np.log2(a / b)) if a > 0 and b > 0 else float('nan')


def master_info():
    return json.load(open(f'{D}/master.json'))


def same_voice(p, mi, cache={}):
    e = emb(p)
    if 'm' not in cache: cache['m'] = emb(MASTER); cache['imp'] = [emb(x) for x in mi['impostors']]
    sm = float(e @ cache['m']); si = max([float(e @ x) for x in cache['imp']] or [0.0])
    return {'sv_master': round(sm, 3), 'sv_imp_max': round(si, 3), 'sv_rel': sm > si, 'sv_abs': sm >= 0.86}


def glitch(p):
    """Clipping and silence glitches. Hard clipping = >= 2 runs of >= 4 samples within 0.1 % of the peak (a natural
    peak spans <= 2 samples at that tolerance even at 48 kHz). Silence on 16 kHz 20 ms frames, threshold
    max(-45 dB, loudest - 40 dB): lead > 1.0 s, trail > 1.5 s, an inner pause > 2.0 s, or > 2.0 s of sound after the
    last (before the first) word Whisper heard (babble / tail garbage)."""
    a, sr = sf.read(p, dtype='float32', always_2d=True); a = a.mean(1)
    pk = float(np.abs(a).max()) if len(a) else 0.0
    runs = 0
    if pk > 0.3:
        hit = np.abs(a) >= 0.999 * pk
        d = np.diff(np.concatenate([[0], hit.astype(np.int8), [0]]))
        st_, en_ = np.where(d == 1)[0], np.where(d == -1)[0]
        runs = int(np.sum((en_ - st_) >= 4))
    x = load16(p); hop, win = 160, 320
    n = max(1, 1 + (len(x) - win) // hop)
    fr = np.lib.stride_tricks.sliding_window_view(np.pad(x, (0, max(0, win - len(x)))), win)[::hop][:n]
    db = 10 * np.log10(np.mean(fr ** 2, axis=1) + 1e-10)
    thr = max(-45.0, float(db.max()) - 40.0); v = db > thr
    if not v.any():
        return {'peak': round(pk, 3), 'clip_runs': runs, 'glitch': True, 'why': 'no sound'}
    idx = np.where(v)[0]; first, last = idx[0] * hop / 16000, (idx[-1] * hop + win) / 16000
    dur = len(x) / 16000; lead, trail = first, dur - last
    gaps = np.diff(idx); pause = float((gaps.max() - 1) * hop / 16000) if len(gaps) else 0.0
    w0, w1 = _times.get(p, (None, None))
    tail_x = round(last - w1, 2) if w1 is not None else None
    lead_x = round(w0 - first, 2) if w0 is not None else None
    why = []
    if runs >= 2: why.append(f'clipping ({runs} flat tops)')
    if lead > 1.0: why.append(f'lead silence {lead:.1f}s')
    if trail > 1.5: why.append(f'trail silence {trail:.1f}s')
    if pause > 2.0: why.append(f'inner pause {pause:.1f}s')
    if tail_x is not None and tail_x > 2.0: why.append(f'{tail_x:.1f}s of sound after the last word')
    if lead_x is not None and lead_x > 2.0: why.append(f'{lead_x:.1f}s of sound before the first word')
    return {'peak': round(pk, 3), 'clip_runs': runs, 'lead_s': round(lead, 2), 'trail_s': round(trail, 2),
            'max_pause_s': round(pause, 2), 'tail_after_words_s': tail_x, 'lead_before_words_s': lead_x,
            'glitch': bool(why), 'why': '; '.join(why)}


def hnr(p):
    """Mean harmonics-to-noise ratio (dB) over voiced frames: a breathiness / rasp proxy (low = breathy or rough)."""
    snd = B.parselmouth.Sound(p).convert_to_mono()
    h = snd.to_harmonicity_cc(0.01, 75, 0.1, 1.0).values[0]
    h = h[h > -100]
    return round(float(np.mean(h)), 1) if len(h) else float('nan')


def design_score(r):
    """Local stand-in for the J0 judges (this step does not call them): livelier first, a mid pitch near 197 Hz,
    and a penalty for a breathy / rough voice (HNR < 10 dB)."""
    pen_f0 = max(0.0, abs(r['f0'] - 197) - 10) * 0.3
    pen_h = max(0.0, 10 - r.get('hnr', 12)) * 3 if np.isfinite(r.get('hnr', 12)) else 0.0
    return round(r['live'] - pen_f0 - pen_h, 2)


def design():
    meta = json.load(open(f'{D}/meta.json'))
    p = f'{D}/screen.json'; res = json.load(open(p)) if os.path.exists(p) else {}
    for did, m in meta.items():
        if did in res or did == 'smoke': continue
        f = f'{D}/{did}.wav'; w, hyp = wer(m['text'], f); pr = prosody(f)
        g = glitch(f)
        res[did] = {'desc': m['desc_id'], 'dur': m['dur'], 'wer': w, 'heard': hyp, **pr, 'hnr': hnr(f), 'glitch': g,
                    'pass': 175 <= pr['f0'] <= 225 and w <= 0.15 and 5 <= m['dur'] <= 16 and not g['glitch']}
        res[did]['score'] = design_score(res[did])
        print(did, res[did]['f0'], 'Hz wer', w, 'live', pr['live'], 'hnr', res[did]['hnr'], 'score', res[did]['score'],
              g['why'], 'PASS' if res[did]['pass'] else '', flush=True)
        json.dump(res, open(p, 'w'), indent=1)
    for d in res: res[d].setdefault('score', design_score(res[d]))
    ok = sorted([d for d in res if res[d]['pass']], key=lambda d: -res[d]['score'])
    top, per = [], {}
    for d in ok:
        if per.get(res[d]['desc'], 0) < 2: top.append(d); per[res[d]['desc']] = per.get(res[d]['desc'], 0) + 1
        if len(top) == 4: break
    shutil.rmtree(f'{D}/top4', ignore_errors=True); os.makedirs(f'{D}/top4')
    for d in top: shutil.copy(f'{D}/{d}.wav', f'{D}/top4/{d}_l0.wav')
    print('TOP4', top, flush=True)
    json.dump({'top4': top}, open(f'{D}/top4.json', 'w'))
    if len(top) < 2: print('DESIGN-RETRY-NEEDED: fewer than 2 draws pass (run design_vox.py retry)', flush=True)
    print('DESIGN-SCREEN-DONE', flush=True)


def pick(did):
    res = json.load(open(f'{D}/screen.json')); meta = json.load(open(f'{D}/meta.json'))
    shutil.copy(f'{D}/{did}.wav', MASTER)
    others = [d for d in res if d != did and res[d]['pass']]
    others.sort(key=lambda d: (res[d]['desc'] == res[did]['desc'], -res[d]['live']))
    imps = [f'{D}/{d}.wav' for d in others[:6]]
    if len(imps) < 3: imps += [f'{D}/{d}.wav' for d in res if d != did and f'{D}/{d}.wav' not in imps][:3 - len(imps)]
    em = emb(MASTER); sims = {os.path.basename(x): round(float(emb(x) @ em), 3) for x in imps}
    info = {'draw': did, 'text': meta[did]['text'], 'description': meta[did]['description'], 'seed': meta[did]['seed'],
            'f0': res[did]['f0'], 'impostors': imps, 'impostor_sims_to_master': sims}
    json.dump(info, open(f'{D}/master.json', 'w'), indent=1, ensure_ascii=False)
    print('MASTER', did, res[did]['f0'], 'Hz; impostor sims', sims, flush=True); print('PICK-DONE', flush=True)


def score(drive, m):
    tgt = DRIVES[drive]['f0_target_st']
    return -0.5 * abs(m['st'] - tgt) + (0.05 if DRIVES[drive]['lively'] else 0.02) * m['live']


def refs():
    mi = master_info(); f0m = mi['f0']
    picks, rep = {}, {}
    for drive in DRIVE_ORDER:
        cands = sorted(glob.glob(f'{R}/refs/{drive}_k*.wav')) + ([MASTER] if drive == 'sunny' else [])
        rows = []
        for f in cands:
            text = mi['text'] if f == MASTER else REF_TEXT[drive]
            w, hyp = wer(text, f); pr = prosody(f); sv = same_voice(f, mi); dur = round(sf.info(f).duration, 2)
            g = glitch(f)
            m = {'file': f, 'text': text, 'dur': dur, 'wer': w, **pr, 'st': round(st(pr['f0'], f0m), 2), **sv,
                 'glitch': g['why']}
            m['pass'] = 6 <= dur <= 12 and w <= 0.2 and sv['sv_rel'] and sv['sv_abs'] and not g['glitch']
            m['score'] = round(score(drive, m), 3); rows.append(m)
        ok = [m for m in rows if m['pass']] or [m for m in rows if m['sv_rel'] and m['wer'] <= 0.3 and m['dur'] > 5]
        best = max(ok, key=lambda m: m['score']) if ok else None
        flag = None if best and best['pass'] else ('fallback: no draw passed every gate' if best else 'fallback: master')
        src = best['file'] if best else MASTER
        if src != f'{R}/refs/{drive}.wav': shutil.copy(src, f'{R}/refs/{drive}.wav')
        picks[drive] = {'file': src, 'text': best['text'] if best else mi['text'], 'flag': flag,
                        **({k: best[k] for k in ('dur', 'wer', 'f0', 'st', 'live', 'sv_master', 'sv_imp_max')} if best else {})}
        rep[drive] = rows
        print(drive, '->', os.path.basename(src), picks[drive].get('st'), 'st', picks[drive].get('live'), 'live',
              picks[drive].get('sv_master'), 'sv', flag or '', flush=True)
    # refs/<drive>.wav must say REF_TEXT[drive] (render scripts pass that text): when the master stands in, its own text
    # differs, so record it and let ref_txt() see it through picks.json.
    json.dump({'picks': picks, 'all': rep}, open(f'{R}/refs/picks.json', 'w'), indent=1, ensure_ascii=False)
    print('REFS-SCREEN-DONE', flush=True)


F0_LO, F0_HI, WER_MAX, KEEP = 165.0, 240.0, 0.25, 2


def takes(arm):
    """Per line: measure every take, gate (WER <= 0.25 with tags/laughs stripped; median F0 165-240 Hz; no clipping or
    silence glitch; same voice, relative test), rank the passers by score(), keep the best KEEP (2). When fewer pass,
    the rest are filled by fewest failed gates, then score, and flagged. Writes aud/<arm>_l<i>.wav (rank 1, joined
    in aud/<arm>.wav), aud/<arm>.json (every take's metrics and the picks)."""
    mi = master_info(); f0m = mi['f0']; d = f'{R}/takes/{arm}'
    if not os.path.isdir(d): print(arm, 'no takes'); return
    tmeta = json.load(open(f'{d}/meta.json')) if os.path.exists(f'{d}/meta.json') else {}
    chosen, rec = [], {'arm': arm, 'gates': {'wer_max': WER_MAX, 'f0_hz': [F0_LO, F0_HI], 'glitch': 'none',
                                             'same_voice': 'closer to master than to every impostor'}, 'lines': []}
    for i, line in enumerate(LINES):
        fs = sorted(glob.glob(f'{d}/l{i}_t*.wav'))
        if not fs: print(arm, f'line {i} missing: arm incomplete', flush=True); return
        drive = DRIVE[i]; rows = []
        for f in fs:
            w, hyp = wer(line, f); pr = prosody(f); sv = same_voice(f, mi); g = glitch(f)
            m = {'take': os.path.basename(f), 'wer': w, 'heard': hyp, **pr, 'st': round(st(pr['f0'], f0m), 2), **sv,
                 'dur': round(sf.info(f).duration, 2), 'sr': sf.info(f).samplerate, **{'gl_' + k: v for k, v in g.items()}}
            fails = []
            if not w <= WER_MAX: fails.append('words')
            if not (np.isfinite(pr['f0']) and F0_LO <= pr['f0'] <= F0_HI): fails.append('pitch')
            if g['glitch']: fails.append('glitch')
            if not sv['sv_rel']: fails.append('voice')
            m['fails'] = fails; m['pass'] = not fails
            m['score'] = round(score(drive, m), 3) if np.isfinite(m['st']) else -99.0
            rows.append(m)
        ranked = sorted(rows, key=lambda m: (len(m['fails']), 'words' in m['fails'], -m['score']))
        keep = ranked[:KEEP]
        for r_, m in enumerate(keep): m['rank'] = r_ + 1
        best = keep[0]
        a, sr = sf.read(f'{d}/{best["take"]}', dtype='float32', always_2d=True); a = a.mean(1)
        if chosen and sr != chosen[0][1]: a = librosa.resample(a, orig_sr=sr, target_sr=chosen[0][1]); sr = chosen[0][1]
        chosen.append((a, sr))
        rec['lines'].append({'line': i, 'drive': drive, 'target_st': DRIVES[drive]['f0_target_st'],
                             'kept': [m['take'] for m in keep], 'chosen': best['take'],
                             'flag': ','.join(best['fails']) or None,
                             'n_pass': sum(1 for m in rows if m['pass']), 'takes': rows,
                             'recipe': {m['take']: tmeta.get(m['take'][:-4]) for m in keep}})
        print(arm, i, drive, [m['take'] for m in keep], 'wer', best['wer'], 'f0', best['f0'], 'st', best['st'],
              'live', best['live'], 'sv', best['sv_master'], 'pass', sum(1 for m in rows if m['pass']), '/', len(rows),
              ','.join(best['fails']), flush=True)
    write_audition(arm, [c[0] for c in chosen], chosen[0][1])
    L = rec['lines']
    pick_of = lambda x: next(t for t in x['takes'] if t['take'] == x['chosen'])
    rec['summary'] = {'flags': sum(1 for x in L if x['flag']),
                      'lines_with_2_passing': sum(1 for x in L if x['n_pass'] >= 2),
                      'mean_wer': round(float(np.mean([pick_of(x)['wer'] for x in L])), 3),
                      'mean_live': round(float(np.mean([pick_of(x)['live'] for x in L])), 1),
                      'line_st': [pick_of(x)['st'] for x in L]}
    json.dump(rec, open(f'{R}/aud/{arm}.json', 'w'), indent=1, ensure_ascii=False)
    print(arm, 'TAKES-DONE', json.dumps(rec['summary']), flush=True)


def pack(arms, tag):
    """dl/<arm>/ per arm: for each line the KEEP kept takes as l<i>_r<rank>_16k.wav (16 kHz mono PCM16),
    l<i>_r<rank>_orig.flac (the take at its native rate, lossless; unpacked to .wav on the laptop) and
    l<i>_r<rank>.json (recipe + metrics); plus <arm>.json (all takes' metrics). One tar per arm: dl/<arm>.tar."""
    o = f'{R}/dl'; os.makedirs(o, exist_ok=True)
    for arm in arms:
        jp = f'{R}/aud/{arm}.json'
        if not os.path.exists(jp): print(arm, 'not screened, skipped', flush=True); continue
        rec = json.load(open(jp)); ad = f'{o}/{arm}'
        shutil.rmtree(ad, ignore_errors=True); os.makedirs(ad)
        for x in rec['lines']:
            for t in x['takes']:
                if 'rank' not in t: continue
                src = f'{R}/takes/{arm}/{t["take"]}'; stem = f'{ad}/l{x["line"]}_r{t["rank"]}'
                a, sr = sf.read(src, dtype='float32', always_2d=True); a = a.mean(1)
                sf.write(stem + '_orig.flac', a, sr, subtype='PCM_16')
                a16 = librosa.resample(a, orig_sr=sr, target_sr=16000) if sr != 16000 else a
                sf.write(stem + '_16k.wav', np.clip(a16, -1, 1), 16000, subtype='PCM_16')
                r = {'arm': arm, 'line': x['line'], 'rank': t['rank'], 'take_file': t['take'], 'drive': x['drive'],
                     'text': LINES[x['line']], 'judge_text': L10['judge_text'][x['line']],
                     'recipe': x['recipe'].get(t['take']), 'metrics': {k: v for k, v in t.items() if k != 'rank'},
                     'gates': rec['gates'], 'orig_sr': sr}
                json.dump(r, open(stem + '.json', 'w'), indent=1, ensure_ascii=False)
        shutil.copy(jp, f'{ad}/{arm}.json')
        t = f'{o}/{arm}.tar'
        with tarfile.open(t, 'w') as tf: tf.add(ad, arcname=arm)
        subprocess.run(f"sha256sum {t} | cut -d' ' -f1 > {t}.sha256", shell=True)
        print('PACK', arm, os.path.getsize(t), 'bytes', len(os.listdir(ad)), 'files', flush=True)
    print('PACK-DONE', flush=True)


def autopick():
    """This step has no judges: the master is the top of design()'s local ranking (design_score)."""
    top = json.load(open(f'{D}/top4.json'))['top4']
    if not top: raise SystemExit('no passing design draw')
    print('AUTOPICK', top[0], flush=True); pick(top[0])


if __name__ == '__main__':
    t0 = time.time(); mode = sys.argv[1]
    if mode == 'design': design()
    elif mode == 'pick': pick(sys.argv[2])
    elif mode == 'refs': refs()
    elif mode == 'takes':
        for a in sys.argv[2].split(','): takes(a)
        print('ALL-TAKES-DONE', round(time.time() - t0), 's', flush=True)
    elif mode == 'pack': pack(sys.argv[2].split(','), sys.argv[3] if len(sys.argv) > 3 else 'aud')
    elif mode == 'autopick': autopick()
