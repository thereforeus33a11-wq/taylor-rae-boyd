"""Make a 40 s sample from the longest runs of one cluster. Usage: python runs_sample.py <audio> <seg.json> <cluster> <out.wav> [skip_s=40]"""
import sys, json, subprocess, os
aud, segf, c, out = sys.argv[1:5]
skip = float(sys.argv[5]) if len(sys.argv) > 5 else 40
runs = [r for r in json.load(open(segf))['clusters'][c]['runs_ge3s'] if r[0] >= skip]
runs = sorted(runs, key=lambda r: r[0] - r[1])[:12]
runs = sorted(runs)
args = [f'{aud}@{r[0]+0.2:.2f}:{min(r[1]-r[0]-0.4, 14):.2f}' for r in runs]
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run(['python3', os.path.join(here, 'make_sample.py'), out, '40'] + args, check=True)
print('runs used (start,end):', runs[:8])
