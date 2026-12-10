"""E2a: fixed Southern IPA rewrite of the phone's Kokoro phonemes, then Kokoro-82M (repo ONNX, CPU) renders
standard / rewritten (no breaking) / rewritten (+ /ae/ breaking) with one stock voice and speed.
Usage: python rewrite_render.py <phonemes_std.json from phon.mjs> <out dir>
Rules (DECISION.md, E2a step 2), applied to the phone's phonemes:
  R1 /aI/ -> [a:] word-finally and before voiced sounds (vowels, voiced consonants); keep [aI] before voiceless ones.
  R2 unstressed -IN -> -In at a word end (also before a clitic s/z); stressed (thing) keeps it.
  R3 /E/ -> [I] directly before n or m.
  R4 (variant B only) /ae/ with primary stress in a closed syllable -> [aeI@] (bay-ad breaking).
  Every r is kept: no rule touches r-sounds."""
import json, sys, os, re
import numpy as np, soundfile as sf, onnxruntime as ort

KOKORO = '/home/user/kyoko-agent/taylor/live/vendor/kokoro'
VOICE, SPEED, SR, GAP = os.environ.get('VOICE', 'af_heart'), float(os.environ.get('SPEED', '1.0')), 24000, 0.45
STRESS = 'ˈˌ'
BOUND = set(' .,!?;:—…"“”()')
VOICELESS = set('ptkfθsʃhçxʧ')          # tʃ starts with t
VOWELS = set('aeiouæɐɑɒɔəɚɛɜɪʊʌᵻᵊyøœɨɯɤ')


def r1(s, log):
    out, i = [], 0
    while i < len(s):
        if s[i] == 'a' and i + 1 < len(s) and s[i + 1] == 'ɪ':
            j = i + 2
            nxt = s[j] if j < len(s) else ' '
            if nxt in STRESS:                       # a syllable boundary: look at the next sound
                nxt = s[j + 1] if j + 1 < len(s) else ' '
            if nxt in BOUND or nxt not in VOICELESS:
                out.append('aː'); log.append(('R1', ctx(s, i, 2))); i += 2; continue
        out.append(s[i]); i += 1
    return ''.join(out)


def r2(s, log):
    def f(m):
        if m.start() > 0 and s[m.start() - 1] in STRESS: return m.group(0)
        log.append(('R2', ctx(s, m.start(), 2))); return 'ɪn' + m.group(1)
    return re.sub(r'ɪŋ([sz]?)(?=[\s.,!?;:—…]|$)', f, s)


def r3(s, log):
    def f(m):
        log.append(('R3', ctx(s, m.start(), 2))); return 'ɪ' + m.group(1)
    return re.sub(r'ɛ([nm])', f, s)


def r4(s, log):
    out, i = [], 0
    while i < len(s):
        if s[i] == 'æ' and i > 0 and s[i - 1] == 'ˈ':
            a = s[i + 1] if i + 1 < len(s) else ' '
            b = s[i + 2] if i + 2 < len(s) else ' '
            closed = a not in VOWELS and a not in BOUND and a not in STRESS and (b in BOUND or (b not in VOWELS and b not in STRESS))
            if closed:
                out.append('æɪə'); log.append(('R4', ctx(s, i, 1))); i += 1; continue
        out.append(s[i]); i += 1
    return ''.join(out)


def ctx(s, i, n):
    a = s.rfind(' ', 0, i) + 1
    b = min([k for k in (s.find(c, i + n) for c in ' .,!?') if k >= 0] or [len(s)])
    return s[a:b]


def rewrite(std, breaking):
    log = []
    s = r2(std, log)
    s = r1(s, log)
    s = r3(s, log)
    if breaking: s = r4(s, log)
    return s, log


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    rows = json.load(open(src))
    vocab = json.load(open(f'{KOKORO}/models/kokoro/tokenizer.json'))['model']['vocab']
    voice = np.fromfile(f'{KOKORO}/voices/{VOICE}.bin', dtype=np.float32).reshape(-1, 256)
    sess = ort.InferenceSession(f'{KOKORO}/models/kokoro/onnx/model_quantized.onnx', providers=['CPUExecutionProvider'])
    variants = {'std': [], 'rwA': [], 'rwB': []}
    for r in rows:
        r['rwA'], r['log_rwA'] = rewrite(r['std'], False)
        r['rwB'], r['log_rwB'] = rewrite(r['std'], True)
    dropped = {}
    for v in variants:
        clips = []
        for r in rows:
            ph = r[v]
            ids = [vocab[c] for c in ph if c in vocab]
            for c in ph:
                if c not in vocab: dropped[c] = dropped.get(c, 0) + 1
            ids = [0] + ids[:510] + [0]
            n = len(ids) - 2
            style = voice[min(max(n, 0), 509)][None, :]   # kokoro-js generate_from_ids: row = token count
            wav = sess.run(None, {'input_ids': np.array([ids], dtype=np.int64), 'style': style,
                                  'speed': np.array([SPEED], dtype=np.float32)})[0][0]
            sf.write(f'{out}/{v}_l{r["i"]}.wav', wav, SR)
            clips.append(wav)
            r[f'n_tok_{v}'] = n
            r[f'dur_{v}'] = round(len(wav) / SR, 2)
        gap = np.zeros(int(GAP * SR), dtype=np.float32)
        joined = np.concatenate([x for c in clips for x in (c, gap)][:-1])
        sf.write(f'{out}/{v}.wav', joined, SR)
        print(v, 'joined', round(len(joined) / SR, 1), 's')
    json.dump({'voice': VOICE, 'speed': SPEED, 'gap_s': GAP, 'dropped_symbols': dropped, 'rows': rows},
              open(f'{out}/rewrite_log.json', 'w'), ensure_ascii=False, indent=1)
    for r in rows:
        print(f'L{r["i"]} std: {r["std"]}\n   rwA: {r["rwA"]}\n   rwB: {r["rwB"]}')
        print('   changes A:', '; '.join(f'{a}:{b}' for a, b in r['log_rwA']))
        print('   extra B  :', '; '.join(f'{a}:{b}' for a, b in r['log_rwB'] if a == 'R4'))
    print('symbols not in the Kokoro vocab (dropped):', dropped)


if __name__ == '__main__':
    main()
