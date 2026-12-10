"""Shared bits for the voice10 smoke tests. Reference = our own generated clip from voice7 (never a real person, never a built-in voice)."""
import json, os, time
V10 = '/workspace/taylor/voice10'
OUT = f'{V10}/smoke/out'; RES = f'{V10}/smoke/res'
os.makedirs(OUT, exist_ok=True); os.makedirs(RES, exist_ok=True)
REF = '/workspace/taylor/voice7/smoke/ref_ours.wav'
REF_TEXT = ("Heya. Yeah, that's yours right there. Napkins is already in the bag. Took me ten minutes into a headwind, "
            "felt like I was pedalin' through gravy. Ya have a good one, now.")
LINE = json.load(open(f'{V10}/lines10_him.json'))['lines'][1]   # "Go on, keep looking, I don't mind one bit. ..."


def timed(f):
    t = time.time(); r = f(); return r, round(time.time() - t, 2)


def save(name, d):
    json.dump(d, open(f'{RES}/{name}.json', 'w'), indent=1)
    print(name, json.dumps(d)[:1500], flush=True)
