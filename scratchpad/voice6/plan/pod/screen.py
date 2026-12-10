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


def asr(p):
    global _asr
    if _asr is None:
        from faster_whisper import WhisperModel
        _asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
    segs, _ = _asr.transcribe(load16(p), language='en', beam_size=5)
    return ' '.join(s.text.strip() for s in segs)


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


def design():
    meta = json.load(open(f'{D}/meta.json'))
    p = f'{D}/screen.json'; res = json.load(open(p)) if os.path.exists(p) else {}
    for did, m in meta.items():
        if did in res or did == 'smoke': continue
        f = f'{D}/{did}.wav'; w, hyp = wer(m['text'], f); pr = prosody(f)
        res[did] = {'desc': m['desc_id'], 'dur': m['dur'], 'wer': w, 'heard': hyp, **pr,
                    'pass': 175 <= pr['f0'] <= 225 and w <= 0.15 and 5 <= m['dur'] <= 16}
        print(did, res[did]['f0'], 'Hz wer', w, 'live', pr['live'], 'PASS' if res[did]['pass'] else '', flush=True)
        json.dump(res, open(p, 'w'), indent=1)
    ok = sorted([d for d in res if res[d]['pass']], key=lambda d: -res[d]['live'])
    top, per = [], {}
    for d in ok:
        if per.get(res[d]['desc'], 0) < 2: top.append(d); per[res[d]['desc']] = per.get(res[d]['desc'], 0) + 1
        if len(top) == 4: break
    shutil.rmtree(f'{D}/top4', ignore_errors=True); os.makedirs(f'{D}/top4')
    for d in top: shutil.copy(f'{D}/{d}.wav', f'{D}/top4/{d}_l0.wav')
    print('TOP4', top, flush=True)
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
            m = {'file': f, 'text': text, 'dur': dur, 'wer': w, **pr, 'st': round(st(pr['f0'], f0m), 2), **sv}
            m['pass'] = 6 <= dur <= 12 and w <= 0.2 and sv['sv_rel'] and sv['sv_abs']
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


def takes(arm):
    mi = master_info(); f0m = mi['f0']; d = f'{R}/takes/{arm}'
    if not os.path.isdir(d): print(arm, 'no takes'); return
    chosen, rec = [], {'arm': arm, 'lines': []}
    for i, line in enumerate(LINES):
        fs = sorted(glob.glob(f'{d}/l{i}_t*.wav'))
        if not fs: print(arm, f'line {i} missing: arm incomplete'); return
        drive = DRIVE[i]; rows = []
        for f in fs:
            w, hyp = wer(line, f); pr = prosody(f); sv = same_voice(f, mi)
            m = {'take': os.path.basename(f), 'wer': w, 'heard': hyp, **pr, 'st': round(st(pr['f0'], f0m), 2), **sv,
                 'dur': round(sf.info(f).duration, 2)}
            m['score'] = round(score(drive, m), 3); rows.append(m)
        ok = [m for m in rows if m['wer'] <= 0.25 and m['sv_rel']]
        if ok: best, flag = max(ok, key=lambda m: m['score']), None
        else:
            okw = [m for m in rows if m['wer'] <= 0.25]
            best, flag = (max(okw, key=lambda m: m['sv_master']), 'voice') if okw else (min(rows, key=lambda m: m['wer']), 'words')
        a, sr = sf.read(f'{d}/{best["take"]}', dtype='float32', always_2d=True); a = a.mean(1)
        if chosen and sr != chosen[0][1]: a = librosa.resample(a, orig_sr=sr, target_sr=chosen[0][1]); sr = chosen[0][1]
        chosen.append((a, sr))
        rec['lines'].append({'line': i, 'drive': drive, 'target_st': DRIVES[drive]['f0_target_st'], 'chosen': best['take'],
                             'flag': flag, 'takes': rows})
        print(arm, i, drive, best['take'], 'wer', best['wer'], 'st', best['st'], 'live', best['live'], 'sv',
              best['sv_master'], flag or '', flush=True)
    write_audition(arm, [c[0] for c in chosen], chosen[0][1])
    L = rec['lines']
    rec['summary'] = {'flags': sum(1 for x in L if x['flag']), 'mean_wer': round(float(np.mean([next(t['wer'] for t in x['takes'] if t['take'] == x['chosen']) for x in L])), 3),
                      'line_st': [next(t['st'] for t in x['takes'] if t['take'] == x['chosen']) for x in L]}
    json.dump(rec, open(f'{R}/aud/{arm}.json', 'w'), indent=1, ensure_ascii=False)
    print(arm, 'TAKES-DONE flags', rec['summary']['flags'], 'line st', rec['summary']['line_st'], flush=True)


def pack(arms, tag):
    o = f'{R}/dl'; os.makedirs(o, exist_ok=True); names = []
    for arm in arms:
        for f in sorted(glob.glob(f'{R}/aud/{arm}_l*.wav')):
            a, sr = sf.read(f, dtype='float32', always_2d=True); a = a.mean(1)
            if sr != 24000: a = librosa.resample(a, orig_sr=sr, target_sr=24000)
            n = os.path.basename(f); sf.write(f'{o}/{n}', a, 24000, subtype='PCM_16'); names.append(n)
        if os.path.exists(f'{R}/aud/{arm}.json'): shutil.copy(f'{R}/aud/{arm}.json', f'{o}/{arm}.json'); names.append(f'{arm}.json')
    t = f'{o}/{tag}.tar'
    with tarfile.open(t, 'w') as tf:
        for n in names: tf.add(f'{o}/{n}', arcname=n)
    subprocess.run(f"sha256sum {t} | cut -d' ' -f1 > {t}.sha256", shell=True)
    print('PACK', t, os.path.getsize(t), 'bytes', len(names), 'files', flush=True); print('PACK-DONE', flush=True)


if __name__ == '__main__':
    t0 = time.time(); mode = sys.argv[1]
    if mode == 'design': design()
    elif mode == 'pick': pick(sys.argv[2])
    elif mode == 'refs': refs()
    elif mode == 'takes':
        for a in sys.argv[2].split(','): takes(a)
        print('ALL-TAKES-DONE', round(time.time() - t0), 's', flush=True)
    elif mode == 'pack': pack(sys.argv[2].split(','), sys.argv[3] if len(sys.argv) > 3 else 'aud')
