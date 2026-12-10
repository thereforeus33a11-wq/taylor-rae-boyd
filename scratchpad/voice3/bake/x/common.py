"""Shared bits for the accent bake-off (pod side): lines, respelling, instructs, audition writer."""
import json, os, re
import numpy as np
ACC = '/workspace/taylor/accent'
LJ = json.load(open(f'{ACC}/lines.json'))
LINES, MOODS = LJ['lines'], LJ['moods']

A = {"i": "Ah", "i'm": "Ah'm", "i'll": "Ah'll", "i'd": "Ah'd", "i've": "Ah've", "my": "mah", "myself": "mahself",
     "time": "tahm", "times": "tahms", "fine": "fahn", "mine": "mahn", "nine": "nahn", "line": "lahn", "lines": "lahns",
     "mind": "mahnd", "ride": "rahd", "side": "sahd", "wide": "wahd", "five": "fahv", "drive": "drahv", "alive": "alahv",
     "tired": "tahrd"}
PINPEN = {"ten": "tin", "pen": "pin", "men": "min", "when": "whin", "them": "thim", "again": "agin",
          "remember": "rimember", "wednesday": "Winsday"}
B = {"get": "git", "gets": "gits", "getting": "gittin'", "fire": "fahr", "tire": "tahr", "tires": "tahrs"}
KEEP_ING = {"thing", "things", "everything", "king", "ring", "sing", "bring", "spring", "string", "wing", "swing", "sting"}


def say(text, tiers=("A", "pinpen", "B")):
    m = dict(A); m.update(PINPEN if "pinpen" in tiers or "B" in tiers else {}); m.update(B if "B" in tiers else {})
    def cap(src, r): return r if src.lower() == "i" or not src[0].isupper() else r[0].upper() + r[1:]
    def w(mt):
        s = mt.group(0); lo = s.lower()
        if lo in m: return cap(s, m[lo])
        base, _, tail = s.partition("'"); bl = base.lower()
        if bl in m: return cap(base, m[bl]) + ("'" + tail if tail else "")
        if bl.endswith("ing") and bl not in KEEP_ING and re.search(r"[aeiouy].*[aeiouy]", bl[:-3] + "i"):
            return base[:-1] + "'" + ("s" if tail == "s" else ("'" + tail if tail else ""))
        return s
    return re.sub(r"[A-Za-z]+(?:'[A-Za-z]+)?", w, text)


SAY = [say(l) for l in LINES]


def texts(kind):
    return SAY if kind == 'say' else LINES


def write_audition(odir, vid, wavs, sr):
    """design.py's layout: <id>_l<i>.wav per line, <id>.wav joined with 0.45 s gaps."""
    import soundfile as sf
    os.makedirs(odir, exist_ok=True)
    gap = np.zeros(int(sr * 0.45), dtype=np.float32)
    ws = [np.asarray(w, dtype=np.float32).reshape(-1) for w in wavs]
    sf.write(f'{odir}/{vid}.wav', np.concatenate([np.concatenate([w, gap]) for w in ws]), sr)
    for i, w in enumerate(ws):
        sf.write(f'{odir}/{vid}_l{i}.wav', w, sr)
