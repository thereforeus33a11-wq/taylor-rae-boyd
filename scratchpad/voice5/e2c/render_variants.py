"""E2c: render the phone's phonemes through texas_rules presets with Kokoro-82M (repo ONNX, CPU), voice af_taylor.
Usage: python render_variants.py <phonemes.json from phon.mjs> <out dir> <variant> [<variant> ...]
A variant is <preset>@<speed>, e.g. std@1.0 rwA@1.0 R2@0.93. Writes <out>/<tag>_l<i>.wav per line and <out>/<tag>.wav
(lines joined with 0.45 s gaps, as E2a), and <out>/rewrite_log.json with the before/after of every changed word."""
import json, sys, os
import numpy as np, soundfile as sf
from kokoro_render import render, SR
from texas_rules import texas_log, PRESETS

VOICE, GAP = os.environ.get('VOICE', 'af_taylor'), 0.45


def tag_of(v):
    preset, speed = v.split('@')
    return preset + ('' if float(speed) == 1.0 else '_s' + speed.replace('.', '')), preset, float(speed)


def main():
    src, out, variants = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    rows = json.load(open(src))
    logp = f'{out}/rewrite_log.json'
    log = json.load(open(logp)) if os.path.exists(logp) else {'voice': VOICE, 'gap_s': GAP, 'variants': {}, 'rows': rows}
    for v in variants:
        tag, preset, speed = tag_of(v)
        assert preset in PRESETS, preset
        clips, info = [], []
        for r in rows:
            ph, changes = texas_log(r['std'], preset)
            wav, n, dropped = render(ph, VOICE, speed)
            assert not dropped, f'symbols dropped by the tokenizer: {dropped}'
            sf.write(f'{out}/{tag}_l{r["i"]}.wav', wav, SR)
            clips.append(wav)
            info.append({'i': r['i'], 'ph': ph, 'changes': changes, 'n_tok': n, 'dur': round(len(wav) / SR, 2)})
        gap = np.zeros(int(GAP * SR), dtype=np.float32)
        joined = np.concatenate([x for c in clips for x in (c, gap)][:-1])
        sf.write(f'{out}/{tag}.wav', joined, SR)
        log['variants'][tag] = {'preset': preset, 'rules': PRESETS[preset], 'speed': speed, 'voice': VOICE,
                                'dur': round(len(joined) / SR, 2), 'lines': info}
        nchg = sum(len(x['changes']) for x in info)
        print(f'{tag}: {len(joined) / SR:.2f} s, {nchg} words changed')
        for x in info:
            print(f'   L{x["i"]}: {x["ph"]}')
            if x['changes']:
                print('       ' + '; '.join(f'{c["before"]}>{c["after"]} [{"+".join(c["rules"])}]' for c in x['changes']))
    json.dump(log, open(logp, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
