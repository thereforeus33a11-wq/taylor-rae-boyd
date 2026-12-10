"""Print word timestamps in ranges: python -I words.py <asr.json> a-b [a-b ...]"""
import sys, json
d = json.load(open(sys.argv[1]))
for r in sys.argv[2:]:
    a, b = map(float, r.split('-'))
    ws = [w for s in d['segments'] for w in s['words'] if a <= w[1] <= b]
    print(f'[{r}]', ' '.join(f"{w[1]:.2f}{w[0]}" for w in ws)); print()
