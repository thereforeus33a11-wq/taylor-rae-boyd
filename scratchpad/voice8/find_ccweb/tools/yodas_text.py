"""Fetch full YODAS2 transcripts for given audio_ids (looked up in hits files) and save {id: {sub, shard, text_url, utts:[[start_s,end_s,text],...]}}.
Usage: python yodas_text.py out.json hits1.jsonl[,hits2...] id1 id2 ...
"""
import sys, json, ssl, urllib.request
out = sys.argv[1]
hits = {}
for fn in sys.argv[2].split(','):
    for l in open(fn):
        try:
            h = json.loads(l)
        except Exception:
            continue
        if 'audio_id' in h:
            hits.setdefault(h['audio_id'], h)
ctx = ssl.create_default_context()
cache, res = {}, {}
for vid in sys.argv[3:]:
    h = hits[vid]
    key = (h['sub'], h['shard'])
    url = f"https://huggingface.co/datasets/espnet/yodas2/resolve/main/data/{h['sub']}/text/{h['shard']:08d}.json"
    if key not in cache:
        cache[key] = {v['audio_id']: v for v in json.loads(urllib.request.urlopen(url, context=ctx, timeout=120).read())}
    v = cache[key][vid]
    utts = []
    for k, t in v['text'].items():
        p = k.split('-')
        utts.append([int(p[-2]) / 100, int(p[-1]) / 100, t])
    res[vid] = {'sub': h['sub'], 'shard': h['shard'], 'text_url': url, 'utts': utts}
    print(vid, len(utts), flush=True)
json.dump(res, open(out, 'w'))
