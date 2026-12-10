"""Blind listening judges for Taylor's voice candidates: is she correct (accent, age, pitch, personality, quick mind)
AND not bland?
Usage: python judge3.py <key.json: blind id -> wav> <out.json>      (REPS env, default 2)
       python judge3.py --rescore <out.json>                       (recompute totals from a finished run; no calls)

Each wav goes to 3 Gemini audio models (via Venice) with a brief built from voice2/VOICE_PROFILE.md and her ID doc,
and is measured locally with the prosody meter voice2/blandness.py. The stages (see voice_pod/RUN.md):
  A  one line: design2.py's <id>_l0.wav (lines.json beside it holds just the reference line). Consistency is not
     scored (one line cannot be inconsistent) and the brief asks for liveliness inside the line.
  B  seven lines: clone_audition.py's <id>.wav (the reference + six Base clones in other moods), per-line wavs beside it.
  C  dataset.py REFS_ONLY=1's moods/all_refs.wav and moods/preview/preview.wav.
  total = .20 overall + .20 expressiveness + .20 accent + .15 personality + .10 naturalness + .10 intelligence
          + .05 age
          - consistency 1 (if < 6, several lines only)
          - flat     0 .. 1.5   (BLANDNESS FLAT_LO 25 -> FLAT_HI 55)
          - pitch    min(1.5, 0.3 x semitones outside 160-230 Hz), on the reference line's own median pitch
          - tags     0.5 per wrong-for-her problem reported by at least half the judges (max 1.5)
          - meter    0.25 per measure the meter puts ABOVE her band (too wide, too fast...; pitch excluded, max 0.75)
  eligible = average accent, personality and age each >= 5. If nothing is eligible the run prints NO WINNER: redesign
  rather than ranking the least-bad.
If the wav sits next to a lines.json, the judges are told the lines and the mood each should carry, and the meter uses
the per-line <stem>_l<i>.wav files (or the file itself when it holds one line). Otherwise it splits the wav at its
longest gaps (NLINES env, or gap-based). Audio is sent as 16 kHz mono (JUDGE_SR env; 0 = as is).
out.json: '<id>|<model>|<rep>' = one judge's JSON, '<id>|prosody' = the meter, '<id>|total' = the score and its parts.
The Venice key is injected by the network proxy; nothing here reads or stores it."""
import json, base64, math, urllib.request, time, re, sys, os, glob, shutil, subprocess, tempfile, collections
import concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.join(os.path.dirname(HERE), 'voice2')
BLAND_PY = os.environ.get('BLAND_PY', os.path.join(V2, 'venv', 'bin', 'python'))
BLAND = os.environ.get('BLAND_SCRIPT', os.path.join(V2, 'blandness.py'))
FLAT_LO, FLAT_HI, FLAT_MAX = float(os.environ.get('FLAT_LO', 25)), float(os.environ.get('FLAT_HI', 55)), 1.5
JUDGE_SR = int(os.environ.get('JUDGE_SR', '16000'))
REPS = int(os.environ.get('REPS', '2'))
MODELS = ['gemini-3-5-flash', 'gemini-4-neon', 'gemini-3-1-pro-preview']
BAD_TAGS = {'general-american', 'cartoon-accent', 'wrong-region-accent', 'dumb-hick', 'breathy-sultry', 'girlish-giggly',
            'anxious-uptalk', 'sad-apologetic', 'narrator-or-assistant', 'shrill-shouty', 'rasp-old-motherly'}
F0_OK = (160.0, 230.0)
TAGS = ['bland-flat', 'general-american', 'narrator-or-assistant', 'cartoon-accent', 'wrong-region-accent', 'dumb-hick',
        'breathy-sultry', 'rasp-old-motherly', 'girlish-giggly', 'anxious-uptalk', 'sad-apologetic', 'cold-stern',
        'shrill-shouty', 'too-slow', 'too-fast', 'artifacts', 'inconsistent-speaker']

BRIEF = """You are a casting director with a trained ear for American regional accents, judging a text-to-speech audition for an original character. Be strict: most auditions are wrong in some way, and a bland one must score low.

THE CHARACTER: Taylor Rae Boyd, 21, a bike courier from a small town in rural East Texas. Sunny, confident and entirely at peace, settled "like a lizard on a hot rock": warm, amused, ambiently flirtatious, talks down to people lovingly like a favorite nephew, brutally honest but sweet about it. Anxiety, self-doubt, apology, sadness and neediness simply do not exist in her. Her intelligence is social and perceptual, not bookish: she reads people instantly, her timing is perfect, she never hesitates, and when a big word comes out bent ("supposably") she says it with total confidence. When something annoys her she goes loud, bright and fast for a few seconds, then she is sunny again.

HOW SHE SHOULD SOUND:
- Instrument: unmistakably a young woman in her early twenties; a grounded LOW-MID pitch, an alto speaking voice (high, squeaky or girlish is wrong; deep, mannish or old is wrong too); warm and full chest voice with a light dry grain; firm, clear voice; a smile you can hear.
- Accent: a NATURAL, lived-in rural Texas (Deep South) drawl she grew up with: "I/my/time/ride" flattened to "Ah/mah/tahm/rahd", stressed short vowels stretched into two-part glides ("bad" = "bay-ad", "well" = "we-ell"), "pen" like "pin", every -ing said -in', small words swallowed ("gonna", "'bout"), r's fully pronounced. The vowels must be Southern in EVERY line, plain words included, not just in the slang. "Ya" is "yuh"; "welp" is one drawled syllable.
- Music: lively pitch that moves INSIDE the stressed vowels (amused lifts, teasing slides), statements that fall and land low and certain, no uptalk; uneven drawl timing (long stressed vowels, quick little words); short sentences with a deliberate beat before the punchline{contrast}.

WRONG FOR HER: bland or flat (same melody on every sentence, even syllable timing, one energy level); neutral General American; a polished narrator, audiobook or virtual-assistant read; a cartoon accent (hillbilly honk, "yee-haw", twang hammered on every word, r-dropping Southern belle); a non-Texas accent (Cajun, Appalachian, British, generic "country" put on); a dumb-hick caricature (evenly slow, monotone, slurred, confused); breathy, whispery or sultry; smoker's rasp, old or motherly; little-girl, bubbly cheerleader or giggly; anxious, uptalking, hesitant ("um", restarts); sad, wistful, apologetic or pleading; cold or stern; shrill or real rage.
{lines}
Listen to the whole audition and score it, 1-10 each (10 = exactly her):
- accent_authenticity: a native rural Texas drawl a local would believe, present in every line (1 = General American OR a fake/cartoon accent)
- personality_fit: sunny, settled, confident, warm, amused, teasing, never anxious or sad
- intelligence_fit: quick, sharp and socially smart: instant, certain, perfectly timed (1 = a slow dim caricature OR a careful, bookish, polished narrator)
- expressiveness: pitch movement inside words, an audible smile, uneven drawl timing, mood contrast between lines (1 = bland and flat)
- naturalness: sounds like a real person talking, no synthetic artifacts
- age_fit: a woman of about 21
- consistency: the same speaker in every line (10) or different-sounding speakers (1){cons_note}
- overall_fit: how right this voice is for Taylor overall

Reply with JSON only:
{{"accent_authenticity":1-10,"personality_fit":1-10,"intelligence_fit":1-10,"expressiveness":1-10,"naturalness":1-10,"age_fit":1-10,"consistency":1-10,"overall_fit":1-10,"pitch":"low|low-mid|mid|mid-high|high","accent_heard":"one phrase: the accent you actually hear","problems":["zero or more of: {tags}"],"worst_problem":"the single worst problem, one sentence, or empty","describe":"one sentence"}}"""
SCORES = ['accent_authenticity', 'personality_fit', 'intelligence_fit', 'expressiveness', 'naturalness', 'age_fit',
          'consistency', 'overall_fit']
W = {'overall_fit': .20, 'expressiveness': .2, 'accent_authenticity': .2, 'personality_fit': .15, 'naturalness': .1,
     'intelligence_fit': .10, 'age_fit': .05}


def lines_for(path):
    """design.py's lines.json beside the wav (or its parent): the lines in order, with their moods."""
    for d in (os.path.dirname(path), os.path.dirname(os.path.dirname(path))):
        f = os.path.join(d, 'lines.json')
        if os.path.exists(f):
            j = json.load(open(f))
            return j['lines'], j.get('moods') or [''] * len(j['lines'])
    return None, None


def brief_for(path):
    lines, moods = lines_for(path)
    block, one = '', bool(lines) and len(lines) == 1
    if one:
        block = (f'\nTHE AUDITION is ONE line, her everyday voice [{moods[0]}]: "{lines[0]}"\nJudge the voice itself: '
                 'this exact clip is the reference every other line of hers will be cloned from, so its pitch, accent, '
                 'timbre and liveliness are what she will sound like everywhere.\n')
    elif lines:
        block = ('\nTHE AUDITION reads these lines in order, about half a second apart (judge each against its mood):\n'
                 + '\n'.join(f'{i + 1}. [{m}] "{l}"' for i, (l, m) in enumerate(zip(lines, moods))) + '\n')
    contrast = '' if one else (', and clear contrast between moods (lazy and low on the porch line, loud and fast on '
                               'the annoyed line) while staying the same person')
    return BRIEF.format(lines=block, tags=', '.join(TAGS), contrast=contrast,
                        cons_note=' (one line: give 10)' if one else '')


def audio_b64(path, tmp, name):
    """16 kHz mono PCM copy (smaller request; Gemini resamples to 16 kHz itself), or the file as is."""
    if JUDGE_SR and shutil.which('ffmpeg'):
        out = os.path.join(tmp, re.sub(r'[^\w.-]', '_', name) + f'_{JUDGE_SR}.wav')
        if subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', str(JUDGE_SR),
                           '-c:a', 'pcm_s16le', out]).returncode == 0:
            path = out
    return base64.b64encode(open(path, 'rb').read()).decode()


def ask(model, brief, b64):
    body = {'model': model, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': brief},
            {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]}],
            'max_tokens': 3000, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
    err = ''
    for a in range(3):
        try:
            r = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                       headers={'Content-Type': 'application/json'})
            t = json.load(urllib.request.urlopen(r, timeout=240))['choices'][0]['message']['content'] or ''
            x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
            for s in SCORES:                              # accept "8" as 8; reject missing or out-of-range scores
                try: x[s] = float(x[s])
                except (KeyError, TypeError, ValueError): pass
            if all(isinstance(x.get(s), float) and 1 <= x[s] <= 10 for s in SCORES):
                return x
            err = 'bad scores: ' + t[:120]
        except Exception as e:
            err = str(e)[:160]
        time.sleep(3 + 3 * a)
    return {'error': err}


def prosody(path, tmp):
    """The meter on this audition: per-line wavs if design.py left them, else the joined wav split at its gaps."""
    if not (os.path.exists(BLAND_PY) and os.path.exists(BLAND)):
        return {'error': f'meter not found ({BLAND_PY}, {BLAND})'}
    lines, moods = lines_for(path)
    stem = path[:-4] if path.endswith('.wav') else path
    per = sorted(glob.glob(glob.escape(stem) + '_l[0-9]*.wav'), key=lambda f: int(re.search(r'_l(\d+)\.wav$', f).group(1)))
    if lines and len(lines) == 1:                        # stage A: the file is the one line
        per = [path]
    if len(per) >= 2 or (lines and len(lines) == 1):
        d = tempfile.mkdtemp(dir=tmp)
        for i, f in enumerate(per):                      # zero-padded links keep the line order in the meter's sort
            os.symlink(os.path.abspath(f), os.path.join(d, f'l{i:02d}.wav'))
        target, split, n = d, False, 0
    else:
        target, split, n = path, True, len(lines) if lines else int(os.environ.get('NLINES', 0) or 0)
    code = ("import sys, json; sys.path.insert(0, sys.argv[1]); import blandness as b\n"
            "s = b.load(sys.argv[2], sys.argv[3] == '1', int(sys.argv[4]) or None)\n"
            "r = b.voice_report('v', s)\n"
            "if 'agg' in r: r['taylor'] = b.taylor_check(r['agg'])\n"
            "print(json.dumps(r, default=float))")
    p = subprocess.run([BLAND_PY, '-I', '-c', code, os.path.dirname(os.path.abspath(BLAND)), target,
                        '1' if split else '0', str(n if n > 1 else 0)], capture_output=True, text=True)
    if p.returncode:
        return {'error': (p.stderr or p.stdout)[-300:]}
    r = json.loads(p.stdout.strip().splitlines()[-1])
    if 'error' in r:
        return {'error': r['error']}
    g = r['agg']
    out = {'blandness': round(r['blandness'], 1), 'spread': round(r['spread'], 1) if r['spread'] == r['spread'] else None,
           'n_lines': r['n_lines'], 'source': 'per-line wavs' if per else 'split',
           'f0_median_hz': round(g['f0_median_hz']), 'f0_sd_st': round(g['f0_sd_st'], 2),
           'f0_range_st': round(g['f0_range_st'], 2), 'f0_vel_st_s': round(g['f0_vel_st_s'], 1),
           'dur_cv': round(g['dur_cv'], 2), 'int_sd_db': round(g['int_sd_db'], 1), 'art_rate': round(g['art_rate'], 2),
           'pauses_10syl': round(g['pauses_10syl'], 2),
           'taylor_band': {k: v for k, v in r.get('taylor', {}).items() if v != 'ok'}}
    # per-line register / loudness / tempo, so mood contrast is visible (does the bike line sit above the porch line?)
    ls = r.get('lines', [])
    if ls and lines and len(ls) == len(lines):
        out['per_line'] = [{'mood': m, 'f0_hz': round(l['f0_median_hz']), 'f0_st': round(l['f0_mean_st'], 1),
                            'int_db': round(l['int_mean_db'], 1), 'rate': round(l['art_rate'], 2)} for m, l in zip(moods, ls)]
        out['ref_f0_hz'] = out['per_line'][ref_line_for(path)]['f0_hz']
    return out


def ref_line_for(path):
    for d in (os.path.dirname(path), os.path.dirname(os.path.dirname(path))):
        f = os.path.join(d, 'lines.json')
        if os.path.exists(f): return int(json.load(open(f)).get('ref_line', 0))
    return 0


def flat_penalty(p):
    b = p.get('blandness')
    if b is None: return 0.0
    return round(FLAT_MAX * min(1.0, max(0.0, (b - FLAT_LO) / (FLAT_HI - FLAT_LO))), 2)


def pitch_penalty(p):
    """The reference line's own median pitch (stage B/C: line ref_line; else the whole clip) against 160-230 Hz."""
    hz = p.get('ref_f0_hz') or p.get('f0_median_hz')
    if not hz: return 0.0, None
    lo, hi = F0_OK
    out = 12 * math.log2(lo / hz) if hz < lo else (12 * math.log2(hz / hi) if hz > hi else 0.0)
    return round(min(1.5, 0.3 * out), 2), hz


def tag_penalty(tags, n):
    hit = sorted(t for t, c in tags.items() if t in BAD_TAGS and c >= n / 2)
    return round(min(1.5, 0.5 * len(hit)), 2), hit


def meter_penalty(p):
    high = sorted(k for k, v in (p.get('taylor_band') or {}).items() if v == 'HIGH' and k != 'f0_median_hz')
    return round(min(0.75, 0.25 * len(high)), 2), high


def total(v, path, res, p):
    sc = [x for k, x in res.items() if k.startswith(v + '|') and k.count('|') == 2 and 'overall_fit' in x]
    if not sc:
        return {'total': 0, 'error': 'no judge scores', 'eligible': False}, sc, {}
    lines, _ = lines_for(path) if path else (None, None)
    n_lines = len(lines) if lines else p.get('n_lines', 2)
    avg = {s: sum(float(x.get(s, 0)) for x in sc) / len(sc) for s in SCORES}
    base = sum(avg[s] * w for s, w in W.items())
    cons = -1.0 if (n_lines > 1 and avg['consistency'] < 6) else 0.0
    flat = flat_penalty(p)
    pp, hz = pitch_penalty(p)
    tags = collections.Counter(t for x in sc for t in (x.get('problems') or []) if isinstance(t, str))
    tp, hit = tag_penalty(tags, len(sc))
    mp, high = meter_penalty(p)
    elig = all(avg[s] >= 5 for s in ('accent_authenticity', 'personality_fit', 'age_fit'))
    t = {'total': round(base + cons - flat - pp - tp - mp, 2), 'judged': round(base, 2), 'eligible': elig,
         'consistency_penalty': cons, 'flat_penalty': flat, 'pitch_penalty': pp, 'ref_f0_hz': hz,
         'tag_penalty': tp, 'tags_hit': hit, 'meter_penalty': mp, 'meter_high': high,
         'avg': {s: round(a, 2) for s, a in avg.items()}, 'n_judges': len(sc), 'n_lines': n_lines,
         'problems': dict(tags.most_common()),
         'worst_problems': [x.get('worst_problem', '') for x in sc if x.get('worst_problem')]}
    return t, sc, tags


def report(key, res, pros):
    rows = []
    for v, path in key.items():
        p = pros.get(v) or {}; res[f'{v}|prosody'] = p
        t, sc, tags = total(v, path, res, p)
        res[f'{v}|total'] = t
        if not sc:
            rows.append((0, v, os.path.basename(path or ''), 0, 'no scores')); continue
        avg = t['avg']
        ptxt = (f"BLAND {p['blandness']:.0f} SPREAD {p['spread'] if p.get('spread') is not None else '-'} F0 {t['ref_f0_hz']} Hz "
                f"vel {p['f0_vel_st_s']} dur_cv {p['dur_cv']} int_sd {p['int_sd_db']}"
                + (f" out-of-band {','.join(f'{k}:{x}' for k, x in p['taylor_band'].items())}" if p.get('taylor_band') else '')
                if 'blandness' in p else f"meter error: {p.get('error', '')[:60]}")
        rows.append((t['total'], v, os.path.basename(path or ''), len(sc),
                     ('' if t['eligible'] else 'NOT ELIGIBLE | ')
                     + f"ovr {avg['overall_fit']:.1f} exp {avg['expressiveness']:.1f} acc {avg['accent_authenticity']:.1f} "
                     f"per {avg['personality_fit']:.1f} nat {avg['naturalness']:.1f} int {avg['intelligence_fit']:.1f} "
                     f"age {avg['age_fit']:.1f} cons {avg['consistency']:.1f} | -flat {t['flat_penalty']} "
                     f"-cons {-t['consistency_penalty']:g} -pitch {t['pitch_penalty']} -tags {t['tag_penalty']}"
                     f"{' (' + ','.join(t['tags_hit']) + ')' if t['tags_hit'] else ''} -meter {t['meter_penalty']} | {ptxt} | "
                     + '; '.join(sorted(set(str(x.get('accent_heard', ''))[:40] for x in sc))[:3])
                     + ' | ' + ', '.join(f'{tg} x{n}' for tg, n in tags.most_common(3))
                     + ' | worst: ' + str(sc[0].get('worst_problem', ''))[:110]))
    for r in sorted(rows, key=lambda r: r[0], reverse=True): print(*r)
    ok = sorted((r for r in rows if res.get(f'{r[1]}|total', {}).get('eligible')), key=lambda r: r[0], reverse=True)
    print(f"\nWINNER: {ok[0][1]} ({ok[0][2]}, total {ok[0][0]})" if ok else
          '\nNO WINNER: nothing reaches accent, personality and age >= 5. Redesign (RUN.md, stage A) rather than '
          'take the least-bad.')


if len(sys.argv) == 3 and sys.argv[1] == '--rescore':
    OUT = sys.argv[2]
    res = json.load(open(OUT))
    vids = sorted({k.split('|')[0] for k in res})
    key = {v: res.get(f'{v}|total', {}).get('path') for v in vids}
    pros = {v: res.get(f'{v}|prosody', {}) for v in vids}
    report(key, res, pros)
    json.dump(res, open(OUT, 'w'), indent=1)
    sys.exit(0)

KEY, OUT = sys.argv[1], sys.argv[2]
key = json.load(open(KEY))
tmp = tempfile.mkdtemp(prefix='judge3_', dir=os.path.dirname(os.path.abspath(OUT)))
try:
    jobs, pj = {}, {}
    with cf.ThreadPoolExecutor(6) as ex:
        for v, path in key.items():
            pj[v] = ex.submit(prosody, path, tmp)
            brief, b64 = brief_for(path), audio_b64(path, tmp, v)
            for m in MODELS:
                for rep in range(REPS):
                    jobs[(v, m, rep)] = ex.submit(ask, m, brief, b64)
    res = {f'{v}|{m}|{r}': f.result() for (v, m, r), f in jobs.items()}
    pros = {v: f.result() for v, f in pj.items()}
finally:
    shutil.rmtree(tmp, ignore_errors=True)

report(key, res, pros)
for v, path in key.items():
    res[f'{v}|total']['path'] = path
json.dump(res, open(OUT, 'w'), indent=1)
