"""Cheap local Southern pre-filter (PRICE glide weakening) over many short clips of one speaker.
Logic copied from voice7/find_librivox/tools/price_probe.py, adapted to lists of clips.
python -I price_clips.py <list.json: spk -> [clip paths]> <out.jsonl>
Per speaker prints: n PRICE tokens, median dF2 (Hz; small = Southern monophthong), share dF2<300, f0 median."""
import sys, json, subprocess, tempfile, os, wave, re
import numpy as np
import parselmouth
from faster_whisper import WhisperModel

PRICE_VOICED = set('''i i'm i'll i've i'd my by why buy eye eyes time times find mind kind behind side tried cried died
while smile fine line mine nine die lie lies high five alive arrived wide child mild wild ride rise size wise prize
shine shy try dry fly sky tide hide guide inside beside reply replied deny denied surprise surprised
ivy iron tired fire wire hire desire admire'''.split())

m = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=4)


def tokens(path):
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', '16000', tmp], check=True)
    w = wave.open(tmp); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(a, beam_size=1, word_timestamps=True, vad_filter=False)
    words = [(re.sub(r"[^a-z']", '', x.word.lower()), x.start, x.end) for s in segs for x in s.words]
    snd = parselmouth.Sound(tmp)
    fm = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500)
    pitch = snd.to_pitch(time_step=0.005, pitch_floor=120, pitch_ceiling=500)
    f0all = pitch.selected_array['frequency']; f0all = f0all[f0all > 0]
    out = []
    for wd, s, e in words:
        if wd not in PRICE_VOICED or e - s < 0.08 or e - s > 0.8: continue
        ts = np.arange(s, e, 0.005)
        f1 = np.array([fm.get_value_at_time(1, t) for t in ts]); f2 = np.array([fm.get_value_at_time(2, t) for t in ts])
        f0 = np.array([pitch.get_value_at_time(t) for t in ts])
        ok = ~np.isnan(f0) & ~np.isnan(f2) & ~np.isnan(f1)
        idx = np.where(ok)[0]
        if len(idx) < 8: continue
        v1, v2 = f1[idx], f2[idx]
        k = int(np.argmax(v1[: max(2, int(0.7 * len(idx)))]))
        nuc2 = float(np.median(v2[max(0, k - 2): k + 3])); nuc1 = float(np.median(v1[max(0, k - 2): k + 3]))
        after2 = v2[k + 1:]
        if len(after2) < 4 or nuc1 < 550: continue
        out.append(float(np.percentile(after2, 85) - nuc2))
    os.remove(tmp)
    return out, list(f0all), ' '.join(w for w, _, _ in words)


if __name__ == '__main__':
    lst = json.load(open(sys.argv[1])); outp = sys.argv[2]
    done = set()
    if os.path.exists(outp):
        done = {json.loads(l)['spk'] for l in open(outp)}
    for spk, clips in lst.items():
        if spk in done: continue
        d, f0 = [], []
        for c in clips:
            try:
                t, f, _ = tokens(c); d += t; f0 += f
            except Exception as e:
                print('ERR', c, e, flush=True)
        d = np.array(d) if d else np.array([np.nan])
        r = {'spk': spk, 'n': int(np.sum(~np.isnan(d))), 'median_dF2': round(float(np.nanmedian(d)), 1),
             'share_flat': round(float(np.nanmean(d < 300)), 3) if np.any(~np.isnan(d)) else None,
             'f0_median': round(float(np.median(f0)), 1) if f0 else None,
             'f0_sd_st': round(float(np.std(12 * np.log2(np.array(f0) / np.median(f0)))), 2) if f0 else None}
        print(json.dumps(r), flush=True)
        open(outp, 'a').write(json.dumps(r) + '\n')
