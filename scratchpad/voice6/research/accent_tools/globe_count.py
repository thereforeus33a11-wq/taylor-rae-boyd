"""Count Southern-US-tagged speakers and hours in the GLOBE_V2 metadata TSV (split, speaker, accent, dur, gender, age)."""
import re, sys, collections, json
rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
SOUTH = re.compile(r"south(ern)?\s*(us|u\.s|united states|american|states|drawl|draw\b|accent)|american south|texa|drawl|southern draw|"
                   r"tennessee|georgia|alabama|carolina|louisiana|new orleans|mississippi|arkansas|oklahoma|kentucky|appalach|"
                   r"virginia|florida|dixie|deep south|cajun|gulf", re.I)
NOT = re.compile(r"south(ern)? (africa|england|london|german|californ|asia|india)|southern african|south african|southwest|"
                 r"south-west|swiss|bangladesh|georgian|new south wales|south east asia|south korea", re.I)
spk = collections.defaultdict(lambda: {'dur': 0.0, 'n': 0, 'acc': set(), 'g': set(), 'age': set()})
for split, s, acc, dur, g, age in rows:
    d = spk[s]; d['dur'] += float(dur); d['n'] += 1; d['acc'].add(acc); d['g'].add(g); d['age'].add(age)
STRONG = re.compile(r"texa|drawl|southern draw|tennessee|alabama|louisiana|new orleans|mississippi|carolina|arkansas|"
                    r"oklahoma|kentucky|appalach|american south|southern (us|u\\.s|united states|american)|dixie|deep south|cajun", re.I)
def label_south(a):
    if STRONG.search(a): return True
    return bool(SOUTH.search(a)) and not NOT.search(a)
south = {s: d for s, d in spk.items() if any(label_south(a) for a in d['acc'])}
tot_h = sum(d['dur'] for d in spk.values()) / 3600
us = {s: d for s, d in spk.items() if any('United States English' in a for a in d['acc'])}
print(f'all: {len(spk)} speakers, {len(rows)} clips, {tot_h:.1f} h')
print(f'"United States English" anywhere in label: {len(us)} speakers, {sum(d["dur"] for d in us.values())/3600:.1f} h')
print(f'Southern-US-tagged (regex, checked by hand below): {len(south)} speakers, {sum(d["n"] for d in south.values())} clips, {sum(d["dur"] for d in south.values())/3600:.2f} h')
by_g = collections.Counter(); h_g = collections.Counter()
for s, d in south.items():
    g = '/'.join(sorted(d['g'])); by_g[g] += 1; h_g[g] += d['dur'] / 3600
print('by gender:', {g: (by_g[g], round(h_g[g], 2)) for g in by_g})
for s, d in sorted(south.items(), key=lambda x: -x[1]['dur']):
    print(f"{s}\t{d['dur']/60:6.1f} min\t{d['n']:4d} clips\t{'/'.join(sorted(d['g']))}\t{'/'.join(sorted(d['age']))}\t{' | '.join(sorted(d['acc']))}")
