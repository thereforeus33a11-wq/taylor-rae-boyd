"""Her moods, in the same voice: helpers for dataset.py (v2).

- MOODS: the six moods the phone voice learns (one Piper speaker id each, sunny = 0), with how each should sound,
  what text drives it, the loudness it is stored at, and how flat a take may be before it is dropped.
- Judge: Whisper (is every word there), WavLM speaker verification (is it still her), and the blandness meter
  (does the melody move, is the timing uneven), all on one take at a time or in batches.
- build_refs(): one reference clip per mood, of the SAME voice: candidates are the winner's own audition line for that
  mood, VoiceDesign of the winning description plus a mood note, and Base clones of mood text from the main reference.
  A candidate is accepted only if its speaker similarity to the main reference is inside the winner's own same-person
  range, every word is heard, and the clones it produces (probe lines) fit the mood and stay her. Resumable.
"""
import json, math, os, re
import numpy as np, torch, torch.nn.functional as F, torchaudio, soundfile as sf, jiwer, parselmouth
from blandness import line_stats, BANDS, band

MOOD_ORDER = ['sunny', 'tease', 'bright', 'flare', 'firm', 'sleepy']   # Piper speaker ids 0..5 (first in the CSV = 0)
MOODS = {
 'sunny': dict(
    note="",  # the main reference itself
    ref_text="Heya. Yeah, that's yours right there. Napkins is already in the bag. Ya have a good one, now.",
    probes=["Got five drops left, then I'm headed for somethin' cold.",
            "Restart it first. Nine times outta ten that's all it wanted.",
            "Tip was four dollars and sixty-five cents. Generous.",
            "Take a left at the feed store, then it's the blue house with the dog."],
    audition=('hello', 'sunny'), f0=0.0, rate=1.0, lively=True, gain_db=-20.0, floor=0.65, sec_word=0.75),
 'tease': dict(
    note="Right now she is teasing someone she likes: a little lower and slower, lazy sliding pitch, a low amused "
         "chuckle in her voice, smiling, in no hurry. Full voice, not breathy.",
    ref_text="Ya keep lookin'. Go on, I'm in no hurry. Ha, ya, I know. Ain't nobody gotta tell me twice, sugar.",
    probes=["Ya, I know. Ya ain't the first to notice, sugar.",
            "So are ya gonna kiss me or narrate it first?",
            "Bless yer heart, ya tried. Solid six.",
            "Lookin's free, darlin'. I'll tell ya when it starts costin'."],
    audition=('flirt', 'teas'), f0=-1.5, rate=0.88, lively=True, gain_db=-21.0, floor=0.60, sec_word=0.85),
 'bright': dict(
    note="Right now she is delighted and excited about good news: brighter, quicker, bigger pitch swings, an "
         "open-mouthed laugh, loud and happy.",
    ref_text="Ha! Y'all ain't even gonna believe this! Gas station's got the blue snowcones back, extra syrup, "
             "dollar fifty! Best day of my whole week!",
    probes=["Ha! Y'all ain't even gonna believe this one!",
            "Hot today. Good. Ride first, then somethin' cold!",
            "Blue raspberry snowcone, extra syrup. Lord, that's church!",
            "Beat him to the top of the hill and he had a motor!"],
    audition=('delight', 'laugh'), f0=2.0, rate=1.10, lively=True, gain_db=-18.5, floor=0.65, sec_word=0.70),
 'flare': dict(
    note="Right now she is comically fed up with her broken bike chain: loud, bright, fast and twangy, exasperated, "
         "stretching the complaint words, then laughing it off. Not truly angry.",
    ref_text="Oh come on! You, sir, are very, very annoyin'! Bad bike! That's like the third time this month! "
             "Gotta tell Jim 'bout it!",
    probes=["Oh come on! Not again, not on this hill!",
            "Bad bike! That's like the third time this month!",
            "That dang chain, get back in place!",
            "Two percent? I charged ya all night, sir!"],
    audition=('irritated', 'flare'), f0=3.5, rate=1.15, lively=True, gain_db=-17.0, floor=0.65, sec_word=0.70),
 'firm': dict(
    note="Right now she is calm and dead serious: lower, slower and level, short sentences that land flat and final, "
         "quiet but firm, no smile in the voice.",
    ref_text="No. Ya sit. I got it. Quit yer frettin'. Now what's makin' ya say that.",
    probes=["Now what's makin' ya say that.",
            "Ya sit. I got it. Quit yer frettin'.",
            "No. That's the whole answer, and it ain't changin'.",
            "They was takin' more than they was givin'. That's all."],
    audition=('honest', 'wrong explanation'), f0=-1.5, rate=0.90, lively=False, gain_db=-21.5, floor=0.50, sec_word=0.85),
 'sleepy': dict(
    note="Right now she is lazy and sleepy on a porch at dusk: low, slow, long drawn-out vowels, content and relaxed, "
         "a little gravel at the ends of phrases. Not sad.",
    ref_text="Welp. Sun's 'bout gone. Porch fan's goin', and I ain't movin' for nobody. Leave it. Mornin' can wait.",
    probes=["Welp. Gnome's still facin' the wrong way. Leave it.",
            "Five more minutes. Sun ain't even up good.",
            "Porch fan's goin', and I ain't movin' for nobody.",
            "Lyin' in the sun like a loaf of bread, why, ya needin' somethin'?"],
    audition=('porch', 'lazy'), f0=-3.0, rate=0.78, lively=False, gain_db=-23.0, floor=0.50, sec_word=0.95),
}

# ---------------------------------------------------------------------------------------------------------------
# text normalisation for the Whisper check: both sides go through this, so her spellings and Whisper's digits agree

ONES = ('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen '
        'seventeen eighteen nineteen').split()
TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety']
ORD = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth',
       'twelve': 'twelfth'}


def n2w(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ('' if n % 10 == 0 else ' ' + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + n2w(n % 100))
    for div, name in ((10 ** 9, 'billion'), (10 ** 6, 'million'), (1000, 'thousand')):
        if n >= div: return n2w(n // div) + ' ' + name + ('' if n % div == 0 else ' ' + n2w(n % div))


def ordinal(n):
    w = n2w(n).split(); last = w[-1]
    w[-1] = ORD.get(last, last[:-1] + 'ieth' if last.endswith('y') else last + 'th')
    return ' '.join(w)


def _numbers(s):
    s = re.sub(r'(?<=\d),(?=\d{3})', '', s)
    s = re.sub(r'\$(\d+)\.(\d\d)\b', lambda m: f"{n2w(int(m[1]))} dollars {n2w(int(m[2]))} cents", s)
    s = re.sub(r'\$(\d+)\b', lambda m: f"{n2w(int(m[1]))} dollars", s)
    s = re.sub(r'\b(\d{1,2}):00\b', lambda m: f"{n2w(int(m[1]))} o'clock", s)
    s = re.sub(r'\b(\d{1,2}):(\d\d)\b', lambda m: f"{n2w(int(m[1]))} {'oh ' + n2w(int(m[2])) if m[2][0] == '0' else n2w(int(m[2]))}", s)
    s = re.sub(r'\b(\d+)(st|nd|rd|th)\b', lambda m: ordinal(int(m[1])), s)
    s = re.sub(r'\b(\d+)%', lambda m: f"{n2w(int(m[1]))} percent", s)
    s = re.sub(r'\b(\d+)\.(\d+)\b', lambda m: f"{n2w(int(m[1]))} point {' '.join(ONES[int(c)] for c in m[2])}", s)
    return re.sub(r'\b\d+\b', lambda m: n2w(int(m[0])), s)


WORDS = {"ya": "you", "ye": "you", "yer": "your", "y'all": "you all", "ya'll": "you all", "gonna": "going to",
         "wanna": "want to", "gotta": "got to", "'bout": "about", "bout": "about", "'cause": "because", "cause": "because",
         "cuz": "because", "'em": "them", "em": "them", "lemme": "let me", "gimme": "give me", "kinda": "kind of",
         "sorta": "sort of", "outta": "out of", "c'mon": "come on", "cmon": "come on", "til": "until", "'til": "until",
         "till": "until", "ol'": "old", "ole": "old", "purty": "pretty", "'nough": "enough", "li'l": "little",
         "lil": "little", "dunno": "don't know", "y'know": "you know", "welp": "well", "an'": "and", "'round": "around",
         "'fore": "before", "okay": "ok", "alright": "all right", "nah": "no", "yep": "yes", "yup": "yes", "yeah": "yes",
         "hon": "hun", "fixin'": "fixing", "ain't": "aint", "ma'am": "maam", "goin'": "going", "doin'": "doing",
         "mornin'": "morning", "ta": "to", "tuh": "to", "'n'": "and", "o'": "of", "whatcha": "what are you",
         "gotcha": "got you", "lotta": "lot of", "y'hear": "you hear", "'n": "and", "n'": "and", "y'": "you"}


def wer_norm(s):
    s = _numbers(s.lower().replace('’', "'"))
    s = re.sub(r"(\w)\1{2,}", r"\1", s)                      # onnnn -> on, sooo -> so
    s = re.sub(r"(?<=[a-z])'(ve|ll|re|m)\b", lambda m: ' ' + {'ve': 'have', 'll': 'will', 're': 'are', 'm': 'am'}[m[1]], s)
    s = re.sub(r"[^a-z0-9' ]", " ", s.replace('-', ' '))
    out = []
    for w in s.split():
        if w in WORDS: w = WORDS[w]
        else:                                                 # ridin' -> riding BEFORE the apostrophes go
            w = re.sub(r"(?<=[a-z]{2})in'$", "ing", w).strip("'")
            w = WORDS.get(w, w)
        if re.fullmatch(r"(ha)+h?|hah|heh", w): w = 'ha'
        if w == 'and': continue                               # "four dollars and sixty" vs "$4.60"
        if out and w == 'ha' and out[-1] == 'ha': continue
        out.extend(w.split())
    return ' '.join(out)


def wer_of(ref, hyp):
    r, h = wer_norm(ref), wer_norm(hyp)
    return jiwer.wer(r or 'x', h or 'y')


def wer_limit(text):
    n = len(text.split())
    return 0.12 if n > 8 else 0.2          # lines of 5-8 words may have one slip; 4 or fewer must be exact


# ---------------------------------------------------------------------------------------------------------------
# audio helpers

def resample(a, sr, to):
    if sr == to: return np.asarray(a, dtype=np.float32)
    return torchaudio.functional.resample(torch.tensor(np.asarray(a, dtype=np.float32)).unsqueeze(0), sr, to)[0].numpy()


def trim(a, sr, db=-40, pad=0.12):
    """Cut leading/trailing silence (keeps `pad` s)."""
    fr = int(sr * 0.01); n = len(a) // fr
    if n < 3: return a
    e = 20 * np.log10(np.sqrt((a[:n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9)
    on = np.where(e > e.max() + db)[0]
    if not len(on): return a
    s, t = max(0, on[0] * fr - int(pad * sr)), min(len(a), (on[-1] + 1) * fr + int(pad * sr))
    return a[s:t]


def set_level(a, sr, target_db):
    """Active-speech RMS to target_db dBFS (frames within 30 dB of the loudest), peak kept under 0.97."""
    fr = int(sr * 0.02); n = max(1, len(a) // fr)
    rms = np.sqrt((a[:n * fr].reshape(n, fr) ** 2).mean(1) + 1e-12)
    act = rms[20 * np.log10(rms) > 20 * np.log10(rms.max()) - 30]
    cur = 20 * np.log10(np.sqrt((act ** 2).mean()) + 1e-9)
    g = 10 ** ((target_db - cur) / 20)
    pk = np.abs(a).max() * g
    if pk > 0.97: g *= 0.97 / pk
    return (a * g).astype(np.float32)


def quiet_gap(a, sr, secs):
    """True if some 1-s window is almost silent (a stall inside the take)."""
    if secs <= 1.2: return False
    c = np.cumsum(np.r_[0.0, (np.abs(a) > 0.01).astype(np.float64)])   # moving 1-s share of non-silent samples
    return ((c[sr:] - c[:-sr]) / sr).min() < 0.02


def live_score(st):
    """The meter's 0-100 LIVELINESS for one line."""
    agg = dict(st); agg['pauses_10syl'] = 10 * st['n_pauses'] / max(1, st['syll'])
    got = [(band(agg.get(k), lo, hi), w) for k, (lo, hi, w) in BANDS.items()]
    got = [(x, w) for x, w in got if np.isfinite(x)]
    return sum(x * w for x, w in got) / sum(w for _, w in got) if got else float('nan')


def stats_of(a, sr, ref_hz):
    """Meter readings for one take (None when too short to judge: < 1 s or < 5 syllable nuclei)."""
    if len(a) < sr: return None
    try:
        st = line_stats(parselmouth.Sound(np.asarray(a, dtype=np.float64), sampling_frequency=sr), ref_hz)
    except Exception:
        return None
    if not st or st['syll'] < 5: return None
    st['live'] = live_score(st)
    return st


def mood_fit(st, mood, canon_rate):
    """How well a take's register and tempo sit where the mood wants them (0 = on target; more negative = off)."""
    m = MOODS[mood]
    if st is None or not np.isfinite(st.get('f0_mean_st', np.nan)): return float('nan')
    d = abs(st['f0_mean_st'] - m['f0']) / 1.5 + abs(math.log(max(0.2, st['art_rate']) / (canon_rate * m['rate']))) / 0.12
    return -d + (0.02 * st['live'] if m['lively'] and np.isfinite(st['live']) else 0.0)


# ---------------------------------------------------------------------------------------------------------------

class Judge:
    """Whisper + WavLM speaker verification + the meter. Embedding model: microsoft/wavlm-base-plus-sv (setup_moods.sh)."""

    def __init__(self, asr):
        from transformers import AutoFeatureExtractor, WavLMForXVector
        self.asr = asr
        self.fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
        self.sv = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').to('cuda').eval()

    def hear(self, a16):
        segs, _ = self.asr.transcribe(np.asarray(a16, dtype=np.float32), language='en', beam_size=5)
        return ' '.join(s.text for s in segs).strip()

    @torch.no_grad()
    def embed(self, wavs16, bs=16):
        out = []
        for i in range(0, len(wavs16), bs):
            chunk = [np.asarray(w, dtype=np.float32)[:16000 * 20] for w in wavs16[i:i + bs]]
            inp = self.fe(chunk, sampling_rate=16000, padding=True, return_attention_mask=True, return_tensors='pt')
            e = self.sv(input_values=inp['input_values'].to('cuda'), attention_mask=inp['attention_mask'].to('cuda')).embeddings
            out.append(F.normalize(e.float(), dim=-1).cpu())
        return torch.cat(out) if out else torch.zeros(0, 512)


def _clip_info(judge, a24, text, canon_e, ref_hz, mood, canon_rate):
    a16 = resample(a24, 24000, 16000)
    heard = judge.hear(a16)
    st = stats_of(resample(a24, 24000, 22050), 22050, ref_hz)
    return {'wer': round(wer_of(text, heard), 3), 'heard': heard,
            'sim': round(float(judge.embed([a16])[0] @ canon_e), 4),
            'live': None if st is None else round(st['live'], 1),
            'f0_st': None if st is None else round(st['f0_mean_st'], 2),
            'rate': None if st is None else round(st['art_rate'], 2),
            'fit': None if st is None else round(mood_fit(st, mood, canon_rate), 3)}


def build_refs(tts, judge, design_dir, vid, li, out_dir, log=print, vd_seeds=4, boot_takes=4):
    """Choose one reference clip per mood (same voice). Returns moods.json content. Resumable per mood."""
    from qwen_tts.inference.qwen3_tts_model import VoiceClonePromptItem
    os.makedirs(out_dir, exist_ok=True)
    jpath = f'{out_dir}/moods.json'
    res = json.load(open(jpath)) if os.path.exists(jpath) else {}
    meta = json.load(open(f'{design_dir}/design.json'))[vid]
    lines = meta.get('lines'); labels = json.load(open(f'{design_dir}/lines.json')).get('moods', []) \
        if os.path.exists(f'{design_dir}/lines.json') else []
    canon_path, canon_text = f'{design_dir}/{vid}_l{li}.wav', lines[li]
    canon24, sr = sf.read(canon_path, dtype='float32')
    canon24 = resample(canon24 if canon24.ndim == 1 else canon24.mean(1), sr, 24000)
    canon_e = judge.embed([resample(canon24, 24000, 16000)])[0]
    canon_item = tts.create_voice_clone_prompt(ref_audio=(canon24, 24000), ref_text=canon_text)[0]

    # the winner's own lines: their speaker similarity to the main reference is the same-person range
    own = []
    for i, t in enumerate(lines):
        p = f'{design_dir}/{vid}_l{i}.wav'
        if i == li or not os.path.exists(p): continue
        w, s = sf.read(p, dtype='float32'); w = resample(w if w.ndim == 1 else w.mean(1), s, 24000)
        own.append((i, t, w, float(judge.embed([resample(w, 24000, 16000)])[0] @ canon_e)))
    same = [x[3] for x in own]
    thr_ref = float(np.clip((min(same) if same else 0.85) - 0.03, 0.75, 0.93))
    canon_f0 = stats_of(resample(canon24, 24000, 22050), 22050, 200.0)
    ref_hz = canon_f0['f0_median_hz'] if canon_f0 else 200.0      # semitones below are relative to her main reference
    canon_st = stats_of(resample(canon24, 24000, 22050), 22050, ref_hz)
    canon_rate = canon_st['art_rate'] if canon_st else 4.2
    res['_calib'] = res.get('_calib', {}) | {'vid': vid, 'li': li, 'canon_text': canon_text, 'ref_hz': ref_hz, 'canon_rate': canon_rate,
                     'thr_ref': thr_ref, 'own_sims': {str(i): round(s_, 4) for i, _, _, s_ in own}}
    log(f'[moods] main reference {vid}_l{li}: F0 {ref_hz:.0f} Hz, rate {canon_rate:.2f} syl/s; same-person sims '
        f'{sorted(round(x, 3) for x in same)} -> reference bar {thr_ref:.3f}')

    def audition_for(mood):
        keys = MOODS[mood]['audition']
        for i, t, w, s_ in own:
            lab = labels[i].lower() if i < len(labels) else ''
            if any(k in lab for k in keys): yield i, t, w, s_

    vd = None
    sim_bar = res['_calib'].get('sim_bar', res.get('sunny', {}).get('probe_sim', 0.8) - 0.04)
    for mood in MOOD_ORDER:
        if mood in res and res[mood].get('path') and os.path.exists(res[mood]['path']):
            log(f'[moods] {mood}: kept {res[mood]["source"]}'); continue
        M = MOODS[mood]
        cands = []
        if mood == 'sunny':
            cands.append({'source': f'audition l{li} (main reference)', 'text': canon_text, 'a': canon24})
        else:
            for i, t, w, s_ in audition_for(mood):
                cands.append({'source': f'audition l{i}', 'text': t, 'a': w})
            if vd is None:
                from qwen_tts import Qwen3TTSModel
                vd = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cuda:0",
                                                   dtype=torch.bfloat16)
            seeds = [meta.get('seed', 0) * 101 + 7] + [1000 + 97 * k for k in range(vd_seeds - 1)]
            for sd in seeds:
                torch.manual_seed(sd)
                w, s = vd.generate_voice_design(text=[M['ref_text']], language=['English'],
                                                instruct=[meta['instruct'] + M['note']])
                cands.append({'source': f'voicedesign seed {sd}', 'text': M['ref_text'], 'a': resample(w[0], s, 24000)})
            w, s = tts.generate_voice_clone(text=[M['ref_text']] * boot_takes, language=['English'] * boot_takes,
                                            voice_clone_prompt=[canon_item] * boot_takes)
            for k, x in enumerate(w):
                cands.append({'source': f'base clone of main reference, take {k}', 'text': M['ref_text'],
                              'a': resample(x, s, 24000)})
        for c in cands:
            c['a'] = trim(c['a'], 24000)
            c.update(_clip_info(judge, c['a'], c['text'], canon_e, ref_hz, mood, canon_rate))
        ok = cands if mood == 'sunny' else [c for c in cands if c['wer'] <= 0.15 and c['sim'] >= thr_ref]
        ok = sorted(ok, key=lambda c: -(c['fit'] if c['fit'] is not None else -99))[:4]
        if mood != 'sunny':      # always in the running: the main reference itself (identity is certain, mood comes from text)
            ok.append({'source': f'audition l{li} (main reference, fallback)', 'text': canon_text, 'a': canon24,
                       **_clip_info(judge, canon24, canon_text, canon_e, ref_hz, mood, canon_rate)})
            cands.append(ok[-1])
        # judge each surviving candidate by what it does as a reference: clone the probe lines from it
        trials, items, texts = [], [], []
        for c in ok:
            it = tts.create_voice_clone_prompt(ref_audio=(c['a'], 24000), ref_text=c['text'])[0]
            modes = [('icl', it)]
            if not c['source'].startswith((f'audition l{li} ', 'base clone')):
                modes.append(('hybrid', VoiceClonePromptItem(ref_code=it.ref_code,
                                                             ref_spk_embedding=canon_item.ref_spk_embedding,
                                                             x_vector_only_mode=False, icl_mode=True, ref_text=c['text'])))
            for mode, item in modes:
                trials.append((c, mode, item))
                for p in M['probes']:
                    items.append(item); texts.append(p)
        wavs, s = tts.generate_voice_clone(text=texts, language=['English'] * len(texts), voice_clone_prompt=items)
        best = None
        for n, (c, mode, item) in enumerate(trials):
            infos = []
            for k, p in enumerate(M['probes']):
                a = trim(resample(wavs[n * len(M['probes']) + k], s, 24000), 24000)
                infos.append(_clip_info(judge, a, p, canon_e, ref_hz, mood, canon_rate) | {'text': p})
            passed = [x for x in infos if x['wer'] <= wer_limit(x['text'])]
            sims = [x['sim'] for x in infos]
            fits = [x['fit'] for x in infos if x['fit'] is not None]
            lives = [x['live'] for x in infos if x['live'] is not None]
            t = {'source': c['source'], 'mode': mode, 'ref_wer': c['wer'], 'ref_sim': c['sim'], 'ref_fit': c['fit'],
                 'probe_pass': len(passed) / len(infos), 'probe_sim': round(float(np.mean(sims)), 4),
                 'probe_sim_min': round(float(np.min(sims)), 4),
                 'probe_fit': round(float(np.mean(fits)), 3) if fits else None,
                 'probe_live': round(float(np.median(lives)), 1) if lives else None, 'probes': infos}
            c.setdefault('trials', []).append(t)
            # identity gate on the clones: as close to her as the main reference's own clones (sunny), give or take
            gate = t['probe_sim'] >= sim_bar - 0.03 and t['probe_pass'] >= 0.75 or c['source'].endswith('fallback)')
            score = (t['probe_fit'] if t['probe_fit'] is not None else -5) + 4 * (t['probe_pass'] - 1) \
                + 10 * min(0.0, t['probe_sim'] - sim_bar) - (0 if gate else 100)
            t['accepted'] = bool(gate)
            log(f'[moods] {mood}: {c["source"]} / {mode}: ref wer {c["wer"]} sim {c["sim"]} | probes pass '
                f'{t["probe_pass"]:.2f} sim {t["probe_sim"]} fit {t["probe_fit"]} live {t["probe_live"]} -> {score:.2f}')
            if best is None or score > best[0]:
                best = (score, c, mode, t)
        score, c, mode, t = best
        path = f'{out_dir}/{mood}.wav'
        sf.write(path, c['a'], 24000)
        res[mood] = {'path': path, 'text': c['text'], 'source': c['source'], 'mode': mode, 'score': round(score, 3),
                     'ref_wer': c['wer'], 'ref_sim': c['sim'], 'probe_pass': t['probe_pass'],
                     'probe_sim': t['probe_sim'], 'probe_sim_min': t['probe_sim_min'], 'probe_fit': t['probe_fit'],
                     'probe_live': t['probe_live'],
                     'candidates': [{k: v for k, v in x.items() if k not in ('a',)} for x in cands]}
        if mood == 'sunny':
            sim_bar = t['probe_sim'] - 0.04
            res['_calib']['sim_bar'] = sim_bar
        log(f'[moods] {mood}: chose {c["source"]} ({mode}), probe sim {t["probe_sim"]}, live {t["probe_live"]}')
        json.dump(res, open(jpath, 'w'), indent=1, default=float)
    if vd is not None:
        del vd; torch.cuda.empty_cache()
    # dataset gates, calibrated on what the chosen references actually produce
    sun = res['sunny']
    sun_sims = [x['sim'] for x in sun['candidates'][0]['trials'][0]['probes']] if sun['candidates'][0].get('trials') else [0.8]
    res['_calib']['thr_take'] = float(os.environ.get('ID_MIN', np.clip(min(sun_sims) - 0.05, 0.60, 0.88)))
    for mood in MOOD_ORDER:
        pl = res[mood].get('probe_live') or 40.0
        res[mood]['live_floor'] = round(float(np.clip(MOODS[mood]['floor'] * pl, 10, 45)), 1)
        res[mood]['live_typical'] = pl
    json.dump(res, open(jpath, 'w'), indent=1, default=float)
    # one file with every chosen reference, for ears (and judge2) to check they are one person
    gap = np.zeros(int(24000 * 0.6), dtype=np.float32)
    sf.write(f'{out_dir}/all_refs.wav', np.concatenate([np.concatenate([sf.read(res[m]['path'], dtype='float32')[0], gap])
                                                         for m in MOOD_ORDER]), 24000)
    return res
