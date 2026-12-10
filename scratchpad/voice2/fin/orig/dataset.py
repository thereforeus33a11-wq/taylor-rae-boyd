"""Step 2 (v2): speak every line in the chosen voice, in her mood, and keep only clean, lively takes of HER.
Usage: python dataset.py <design id, e.g. d_sunny_1> [line index of the main reference; default design.json ref_line]

Why v2: one neutral reference clip gave every line the same tune, and Piper learned a flat average. Now
 1. moodvoice.build_refs: one reference clip per mood (sunny, tease, bright, flare, firm, sleepy) in the SAME voice:
    the winner's own audition line for that mood, VoiceDesign of the winning description plus a mood note, or a Base
    clone of mood text; accepted only if a speaker-verification model (WavLM-SV) puts it, and the clones it makes,
    inside the winner's own same-person range. Saved in out/ds2/moods/ (moods.json says why each was chosen).
 2. Each line of taylor_lines_v2.tsv (id, mood, text) is cloned from its mood's reference, CANDS takes per line.
 3. Every take is checked: Whisper must hear every word, sane length, no stall, still her (speaker similarity), and
    the prosody gate: the meter's liveliness must reach the mood's floor (calibrated on the chosen reference's own
    clones; sleepy and firm may be flatter, the others may not). Of the takes that pass, the liveliest (sleepy/firm:
    the most typical for the mood) that sits best in the mood's register and tempo is kept.
 4. Kept clips are stored at their mood's loudness (flare loud, sleepy soft), not peak-normalised, so Piper hears it.
Out (/workspace/taylor/out/ds2): wavs/*.wav (22,050 Hz), metadata.csv (id|mood|text), takes.tsv (every take's
numbers and why it was dropped), rejects.tsv, moods/, and for Piper metadata_ids.csv (id|mood|text|ids, sunny first so
it is speaker 0) and metadata_ids_single.csv (id|text|ids, for MOODS=0 single-speaker training).
Resumable: kept lines are skipped; rejected lines are tried again on the next run.
Env: CANDS (takes per line, 2), B (lines per batch, 12), ID_MIN (speaker-similarity bar), CPU (meter workers, 8)."""
import json, multiprocessing as mp, os, sys, time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf

T = '/workspace/taylor'; D = f'{T}/out/design'; O = f'{T}/out/ds2'; S = f'{T}/scripts'
sys.path.insert(0, S)
import moodvoice as mv   # noqa: E402

LINES_TSV = os.environ.get('LINES_TSV', f'{S}/taylor_lines_v2.tsv')
IDS_TSV = os.environ.get('IDS_TSV', f'{S}/phone_ids_v2.tsv')
CANDS = int(os.environ.get('CANDS', '2')); B = int(os.environ.get('B', '12')); SR = 22050


def clean(t):
    return t.replace('|', ' ').replace('"', '').strip()


def main():
    vid = sys.argv[1]
    design = json.load(open(f'{D}/design.json'))
    if vid not in design:
        sys.exit(f'{vid} is not in {D}/design.json')
    li = int(sys.argv[2]) if len(sys.argv) > 2 else int(design[vid].get('ref_line', 0))
    rows = [l.rstrip('\n').split('\t') for l in open(LINES_TSV, encoding='utf-8') if l.strip()]
    bad = [r for r in rows if len(r) < 3 or r[1] not in mv.MOODS]
    if bad:
        sys.exit(f'{len(bad)} lines without a known mood, e.g. {bad[0]}')
    ids = {l.split('\t')[0]: l.split('\t')[1] for l in open(IDS_TSV, encoding='utf-8') if l.strip()}
    missing = [r[0] for r in rows if r[0] not in ids]
    if missing:
        sys.exit(f'{len(missing)} lines have no phone ids in {IDS_TSV} (remake it with ids_v2.mjs), e.g. {missing[:3]}')
    os.makedirs(f'{O}/wavs', exist_ok=True)
    done = {l.split('|')[0] for l in open(f'{O}/metadata.csv')} if os.path.exists(f'{O}/metadata.csv') else set()
    todo = [r for r in rows if r[0] not in done]
    print(f'{len(rows)} lines, {len(done)} already kept, {len(todo)} to speak; reference {vid}_l{li}', flush=True)

    # the meter runs in worker processes, started before CUDA so nothing GPU is inherited
    pool = ProcessPoolExecutor(int(os.environ.get('CPU', '8')), mp_context=mp.get_context('spawn'))
    import torch
    from qwen_tts import Qwen3TTSModel
    from qwen_tts.inference.qwen3_tts_model import VoiceClonePromptItem
    from faster_whisper import WhisperModel
    tts = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=torch.bfloat16)
    judge = mv.Judge(WhisperModel("large-v3", device="cuda", compute_type="float16"))

    refs = mv.build_refs(tts, judge, D, vid, li, f'{O}/moods')
    cal = refs['_calib']; ref_hz, canon_rate, thr_take = cal['ref_hz'], cal['canon_rate'], cal['thr_take']
    canon_text = cal['canon_text']
    c24, csr = sf.read(f'{D}/{vid}_l{li}.wav', dtype='float32')
    c24 = mv.resample(c24 if c24.ndim == 1 else c24.mean(1), csr, 24000)
    canon_e = judge.embed([mv.resample(c24, 24000, 16000)])[0]
    canon_item = tts.create_voice_clone_prompt(ref_audio=(c24, 24000), ref_text=canon_text)[0]
    items = {}
    for m in mv.MOOD_ORDER:
        r = refs[m]; a, s = sf.read(r['path'], dtype='float32')
        it = tts.create_voice_clone_prompt(ref_audio=(a, s), ref_text=r['text'])[0]
        if r.get('mode') == 'hybrid':      # the mood's delivery, the main reference's speaker embedding
            it = VoiceClonePromptItem(ref_code=it.ref_code, ref_spk_embedding=canon_item.ref_spk_embedding,
                                      x_vector_only_mode=False, icl_mode=True, ref_text=r['text'])
        items[m] = it
        print(f"mood {m:<7} ref: {r['source']} ({r.get('mode')}), probe sim {r.get('probe_sim')}, "
              f"liveliness floor {r['live_floor']} (typical {r['live_typical']})", flush=True)
    print(f'speaker-similarity bar for takes >= 1.5 s: {thr_take:.3f}', flush=True)

    def why_bad(t, rnd):
        r = t['r']; m = r[1]; M = mv.MOODS[m]; words = len(r[2].split()); secs = len(t['a']) / SR
        if t['wer'] > mv.wer_limit(r[2]): return f"wer {t['wer']:.2f}"
        if not 0.15 * words <= secs <= M['sec_word'] * words + (2.0 if m == 'sleepy' else 1.5): return f'length {secs:.1f}s'
        if mv.quiet_gap(t['a'], SR, secs): return 'stall'
        if secs >= 1.5 and t['sim'] < thr_take: return f"voice {t['sim']:.2f}"
        st = t['st']
        if st is not None and np.isfinite(st['live']):
            floor = refs[m]['live_floor'] * (0.85 if rnd == 2 else 1.0)   # last try: a little more lenient
            if st['live'] < floor: return f"flat {st['live']:.0f}<{floor:.0f}"
        return ''

    def score(t):
        m = t['r'][1]; st = t['st']
        if st is None or not np.isfinite(st['live']): return 15 * t['sim']
        fit = mv.mood_fit(st, m, canon_rate); fit = 0.0 if not np.isfinite(fit) else fit
        base = st['live'] if mv.MOODS[m]['lively'] else -abs(st['live'] - refs[m]['live_typical'])
        return base + 3 * fit + 15 * t['sim']

    meta = open(f'{O}/metadata.csv', 'a'); rej = open(f'{O}/rejects.tsv', 'a'); tk = open(f'{O}/takes.tsv', 'a')
    t0 = time.time()
    for i in range(0, len(todo), B):
        pending = todo[i:i + B]
        for rnd in range(3):
            owners = [r for r in pending for _ in range(CANDS)]
            maxw = max(len(r[2].split()) for r in owners)
            wavs, sr = tts.generate_voice_clone(text=[r[2] for r in owners], language=['English'] * len(owners),
                                                voice_clone_prompt=[items[r[1]] for r in owners],
                                                max_new_tokens=int(13 * (0.95 * maxw + 4)))
            takes = [{'r': r, 'a': mv.trim(mv.resample(w, sr, SR), SR)} for r, w in zip(owners, wavs)]
            futs = [pool.submit(mv.stats_of, t['a'], SR, ref_hz) for t in takes]
            a16 = [mv.resample(t['a'], SR, 16000) for t in takes]
            emb = judge.embed(a16)
            for t, a, e in zip(takes, a16, emb):
                t['heard'] = judge.hear(a); t['wer'] = mv.wer_of(t['r'][2], t['heard']); t['sim'] = float(e @ canon_e)
            for t, f in zip(takes, futs):
                try: t['st'] = f.result(timeout=120)
                except Exception: t['st'] = None
            retry = []
            for r in pending:
                mine = [t for t in takes if t['r'] is r]
                for t in mine: t['why'] = why_bad(t, rnd)
                good = sorted((t for t in mine if not t['why']), key=score, reverse=True)
                for t in mine:
                    st = t['st'] or {}
                    tk.write('\t'.join(map(str, [r[0], r[1], rnd, f"{t['wer']:.3f}", f"{len(t['a']) / SR:.2f}", f"{t['sim']:.4f}",
                                                 f"{st.get('live', float('nan')):.1f}", f"{st.get('f0_mean_st', float('nan')):.2f}",
                                                 f"{st.get('art_rate', float('nan')):.2f}", int(bool(good) and t is good[0]),
                                                 t['why']])) + '\n')
                if good:
                    a = mv.set_level(good[0]['a'], SR, mv.MOODS[r[1]]['gain_db'])
                    sf.write(f'{O}/wavs/{r[0]}.wav', a, SR, subtype='PCM_16')
                    meta.write(f'{r[0]}|{r[1]}|{clean(r[2])}\n')
                elif rnd == 2:
                    rej.write('\t'.join([r[0], r[1], '; '.join(t['why'] for t in mine), r[2],
                                         ' / '.join(t['heard'] for t in mine)]) + '\n')
                else:
                    retry.append(r)
            meta.flush(); rej.flush(); tk.flush()
            if not retry: break
            pending = retry
        n = min(i + B, len(todo)); el = time.time() - t0
        print(f'{n}/{len(todo)}  {el / 60:.0f} min, ~{el / n * (len(todo) - n) / 60:.0f} min left', flush=True)
    pool.shutdown()

    # Piper's files: the phone's own phoneme ids, sunny first (speaker 0), then the other moods in MOOD_ORDER
    kept = [l.rstrip('\n').split('|', 2) for l in open(f'{O}/metadata.csv', encoding='utf-8') if l.strip()]
    kept = {k: (m, t) for k, m, t in kept}
    order = sorted(kept, key=lambda k: (mv.MOOD_ORDER.index(kept[k][0]), k))
    with open(f'{O}/metadata_ids.csv', 'w') as f, open(f'{O}/metadata_ids_single.csv', 'w') as g:
        for k in order:
            m, t = kept[k]
            f.write(f'{k}|{m}|{clean(t)}|{ids[k]}\n'); g.write(f'{k}|{clean(t)}|{ids[k]}\n')

    # summary: how many per mood, why takes died, and whether the moods really sound different
    per = Counter(m for m, _ in kept.values()); want = Counter(r[1] for r in rows)
    why = defaultdict(Counter); live = defaultdict(list); f0 = defaultdict(list); rate = defaultdict(list)
    for l in open(f'{O}/takes.tsv', encoding='utf-8'):
        x = l.rstrip('\n').split('\t')
        if len(x) < 11: continue
        if x[10]: why[x[1]][x[10].split()[0]] += 1
        if x[9] == '1':
            for lst, v in ((live, x[6]), (f0, x[7]), (rate, x[8])):
                if v != 'nan': lst[x[1]].append(float(v))
    for m in mv.MOOD_ORDER:
        print(f"{m:<7} kept {per[m]:>5}/{want[m]:<5} liveliness {np.median(live[m]) if live[m] else float('nan'):5.1f}  "
              f"F0 {np.median(f0[m]) if f0[m] else float('nan'):+5.2f} st  rate {np.median(rate[m]) if rate[m] else float('nan'):4.2f}"
              f"  dropped takes: {dict(why[m].most_common(5))}", flush=True)
        if per[m] < 150:
            print(f'WARNING: only {per[m]} {m} lines; Piper may mumble that mood (aim for 300+)', flush=True)
    reg = [np.median(f0[m]) for m in mv.MOOD_ORDER if f0[m]]; rt = [np.median(rate[m]) for m in mv.MOOD_ORDER if rate[m]]
    if len(reg) > 1:
        print(f'BETWEEN MOODS: register SD {np.std(reg):.2f} st, tempo CV {np.std(rt) / np.mean(rt):.2f} '
              f'(want >= ~1 st and >= ~0.08, else the moods are not doing their job)', flush=True)
    print(f'DATASET-DONE {len(kept)} clips kept of {len(rows)}')


if __name__ == '__main__':
    main()
