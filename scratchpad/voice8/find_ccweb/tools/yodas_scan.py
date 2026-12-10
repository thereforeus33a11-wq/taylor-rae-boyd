"""Scan YODAS2 English transcript shards (CC BY, YouTube CC-BY videos) for videos where the speaker
states an adult age 20-26 (or clear adult life-stage), with female and Southern cues.
Streams each text JSON into memory, keeps only hits. Writes JSON lines.
Usage: python yodas_scan.py out.jsonl subset1:start:end [subset2:start:end ...]
"""
import sys, json, re, ssl, urllib.request, concurrent.futures as cf, time

OUT = sys.argv[1]
JOBS = []
for spec in sys.argv[2:]:
    sub, a, b = spec.split(':')
    for i in range(int(a), int(b)):
        JOBS.append((sub, i))

BASE = 'https://huggingface.co/datasets/espnet/yodas2/resolve/main/data/{sub}/text/{i:08d}.json'
NUM = r'(?:2[0-6]|twenty(?:[- ](?:one|two|three|four|five|six))?)'
AGE_PATS = [
    re.compile(r"\bi(?:'m| am) " + NUM + r"(?: years?(?:-| )old| now| this year)\b"),
    re.compile(r"\bi(?:'ve| have)? just turned " + NUM + r"\b"),
    re.compile(r"\bi turned " + NUM + r" (?:today|yesterday|last week|this week|last month|on)\b"),
    re.compile(r"\bmy (?:2[0-6](?:st|nd|rd|th)|twenty[- ]?(?:first|second|third|fourth|fifth|sixth)|twentieth) birthday\b"),
    re.compile(r"\bas a " + NUM + r"[- ]year[- ]old\b"),
    re.compile(r"\bi(?:'m| am) a " + NUM + r"[- ]year[- ]old\b"),
    re.compile(r"\bi(?:'m| am) (?:about to turn|turning) (?:2[1-6]|twenty[- ](?:one|two|three|four|five|six))\b"),
]
STAGE_PATS = [
    re.compile(r"\bi(?:'m| am) a (?:senior|junior) (?:in|at) (?:college|university)\b"),
    re.compile(r"\bi (?:just )?graduated (?:from )?(?:college|university)\b"),
    re.compile(r"\bmy (?:senior|junior) year (?:of|in|at) (?:college|university)\b"),
    re.compile(r"\b(?:i'm|i am) (?:in|starting) grad(?:uate)? school\b"),
]
FEM = re.compile(r"\b(?:my boyfriend|my husband|my fianc[eé]|as a woman|as a girl|my makeup|my mascara|my lipstick|my bra|pregnan\w*|my period|girl talk|hey girls|my nails|my dress|my hair (?:is|was)|i'm a mom|my sorority|bridesmaid|my wedding dress|hey guys it's)\b")
MALE = re.compile(r"\b(?:my girlfriend|my wife|as a man|as a guy|i'm a dad|my beard)\b")
SOUTH = re.compile(r"\b(?:y'all|yall|texas|houston|dallas|austin|san antonio|alabama|tennessee|nashville|georgia|atlanta|louisiana|mississippi|carolina|arkansas|oklahoma|kentucky|south|southern|country girl|redneck|cowboy|rodeo|ranch)\b")
TEEN = re.compile(r"\b(?:i(?:'m| am) (?:1[0-9]|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen)(?: years?(?:-| )old)?\b|high school|my mom said i|in (?:7th|8th|9th|10th|11th|12th) grade|middle school|freshman year of high)")

ctx = ssl.create_default_context()

def fetch(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=90, context=ctx) as r:
                return r.read()
        except Exception as e:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))

def scan(job):
    sub, i = job
    url = BASE.format(sub=sub, i=i)
    try:
        data = json.loads(fetch(url))
    except Exception as e:
        return [{'error': str(e)[:200], 'sub': sub, 'shard': i}]
    hits = []
    for v in data:
        utts = v['text']
        items = list(utts.items())
        low = [(k, t.lower()) for k, t in items]
        full = ' '.join(t for _, t in low)
        age_hits = []
        for k, t in low:
            for p in AGE_PATS + STAGE_PATS:
                m = p.search(t)
                if m:
                    age_hits.append({'utt': k, 'text': utts[k][:200], 'match': m.group(0)})
        if not age_hits:
            continue
        fem = FEM.findall(full)
        male = MALE.findall(full)
        south = SOUTH.findall(full)
        teen = TEEN.findall(full)
        hits.append({'sub': sub, 'shard': i, 'audio_id': v['audio_id'], 'n_utts': len(items),
                     'age_hits': age_hits[:6], 'fem': fem[:12], 'n_fem': len(fem), 'male': male[:8], 'n_male': len(male),
                     'south': south[:12], 'n_south': len(south), 'teen': [str(x) for x in teen[:8]], 'n_teen': len(teen),
                     'n_words': len(full.split()), 'snippet': full[:400]})
    return hits

n = 0
with open(OUT, 'a') as f, cf.ThreadPoolExecutor(8) as ex:
    for res in ex.map(scan, JOBS):
        for h in res:
            f.write(json.dumps(h) + '\n')
        n += 1
        if n % 25 == 0:
            f.flush(); print(f'{n}/{len(JOBS)} shards', flush=True)
print('done', n)
