import sys, json, glob, os, re, numpy as np, soundfile as sf
sys.path.insert(0, sys.argv[1]); import blandness as b
A = sys.argv[2]; lines = json.load(open(f'{A}/lines.json'))
out = {}
ids = sorted({re.sub(r'_l\d+\.wav$', '', os.path.basename(f)) for f in glob.glob(f'{A}/d_*_l*.wav')})
for v in ids:
    per = [f'{A}/{v}_l{i}.wav' for i in range(7)]
    # rebuild the joined audition exactly as design.py did (0.45 s gaps)
    ws = [sf.read(p, dtype='float32') for p in per]; sr = ws[0][1]
    gap = np.zeros(int(sr * 0.45), dtype=np.float32)
    if not os.path.exists(f'{A}/{v}.wav'):
        sf.write(f'{A}/{v}.wav', np.concatenate([np.concatenate([w, gap]) for w, _ in ws]), sr)
    d = f'{A}/_m_{v}'; os.makedirs(d, exist_ok=True)
    for i, p in enumerate(per):
        q = f'{d}/l{i:02d}.wav'
        if not os.path.exists(q): os.symlink(p, q)
    s = b.load(d, False, None); r = b.voice_report(v, s); r['taylor'] = b.taylor_check(r['agg'])
    g = r['agg']; ls = r['lines']
    out[v] = dict(bland=round(r['blandness'],1), spread=round(r['spread'],1), f0=round(g['f0_median_hz']), sd=round(g['f0_sd_st'],2),
                  vel=round(g['f0_vel_st_s'],1), durcv=round(g['dur_cv'],2), intsd=round(g['int_sd_db'],1), rate=round(g['art_rate'],2),
                  flags={k:x for k,x in r['taylor'].items() if x!='ok'},
                  per=[(round(l['f0_mean_st'],1), round(l['int_mean_db'],1), round(l['art_rate'],2)) for l in ls],
                  secs=[round(len(w)/sr,1) for w,_ in ws])
json.dump(out, open(f'{A}/meter_all.json','w'), indent=1)
for v,x in sorted(out.items(), key=lambda kv: kv[1]['bland']):
    print(f"{v:<13} BL {x['bland']:5.1f} SP {x['spread']:5.1f} F0 {x['f0']:3d} sd {x['sd']:.2f} vel {x['vel']:5.1f} durcv {x['durcv']:.2f} int {x['intsd']:.1f} rate {x['rate']:.2f} {x['flags']}")
print()
print('per-line (f0 st re voice median, int dB, rate) for lines: 0 hello,1 tease,2 honest,3 flare,4 delight,5 porch,6 wrong-expl')
for v,x in sorted(out.items()):
    print(f"{v:<13}", ' '.join(f"{a:+5.1f}/{c:.1f}" for a,_,c in x['per']), ' int', ' '.join(f"{bb:.0f}" for _,bb,_ in x['per']), ' secs', x['secs'])
