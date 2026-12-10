"""Cheap local Southern-accent pre-filter (PRICE glide weakening), used only to decide what to send to the paid judge.
venv/bin/python -I price_probe.py <audio> [start_s] [dur_s] [out.json]
Whisper word timestamps find /aI/ words; Praat (parselmouth) tracks F1/F2 across each word's voiced core.
Diphthong [aI]: F2 rises a lot (and F1 falls). Southern monophthong [a:]: small F2 rise.
Prints median dF2 (Hz), share of tokens with dF2 < 300 Hz, token count."""
import sys, json, subprocess, tempfile, os, wave, re
import numpy as np
import parselmouth
from faster_whisper import WhisperModel

PRICE_VOICED = set('''i i'm i'll i've i'd my by why buy eye eyes time times find mind kind behind side tried cried died
while smile fine line mine nine die lie lies high five alive arrived wide child mild wild ride rise size wise prize
line lined shine shined shy try dry fly sky tide hide guide inside beside reply replied deny denied surprise surprised
idea ivy iron i'd tired fire wire hire desire admire'''.split())


def main():
    p = sys.argv[1]; st = sys.argv[2] if len(sys.argv) > 2 else '30'; du = sys.argv[3] if len(sys.argv) > 3 else '300'
    out = sys.argv[4] if len(sys.argv) > 4 else None
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', st, '-t', du, '-i', p, '-ac', '1', '-ar', '16000', tmp], check=True)
    w = wave.open(tmp); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    m = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=4)
    segs, _ = m.transcribe(a, beam_size=1, word_timestamps=True, vad_filter=False)
    words = [(re.sub(r"[^a-z']", '', x.word.lower()), x.start, x.end) for s in segs for x in s.words]
    snd = parselmouth.Sound(tmp)
    fm = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500)
    pitch = snd.to_pitch(time_step=0.005, pitch_floor=120, pitch_ceiling=450)
    toks = []
    for wd, s, e in words:
        if wd not in PRICE_VOICED or e - s < 0.08 or e - s > 0.8: continue
        ts = np.arange(s, e, 0.005)
        f1 = np.array([fm.get_value_at_time(1, t) for t in ts]); f2 = np.array([fm.get_value_at_time(2, t) for t in ts])
        f0 = np.array([pitch.get_value_at_time(t) for t in ts])
        ok = ~np.isnan(f0) & ~np.isnan(f2) & ~np.isnan(f1)
        idx = np.where(ok)[0]
        if len(idx) < 8: continue
        v1, v2, vt = f1[idx], f2[idx], ts[idx]
        k = int(np.argmax(v1[: max(2, int(0.7 * len(idx)))]))  # nucleus: most open point in the first 70 %
        nuc2 = float(np.median(v2[max(0, k - 2): k + 3])); nuc1 = float(np.median(v1[max(0, k - 2): k + 3]))
        after2, after1 = v2[k + 1:], v1[k + 1:]
        if len(after2) < 4 or nuc1 < 550: continue
        toks.append({'w': wd, 't': round(s + float(st), 2), 'dF2': float(np.percentile(after2, 85) - nuc2),
                     'dF1': float(nuc1 - np.percentile(after1, 15)), 'F1n': nuc1, 'F2n': nuc2})
    os.remove(tmp)
    d = np.array([t['dF2'] for t in toks]) if toks else np.array([np.nan])
    f0all = pitch.selected_array['frequency']; f0all = f0all[f0all > 0]
    res = {'file': p, 'n': len(toks), 'f0_median': round(float(np.median(f0all)), 1) if len(f0all) else None, 'median_dF2': round(float(np.nanmedian(d)), 1),
           'share_flat': round(float(np.mean(d < 300)), 3) if toks else None, 'n_words': len(words)}
    print(json.dumps(res))
    if out: json.dump({'summary': res, 'tokens': toks}, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main()
