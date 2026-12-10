"""Old line set (written for an older, sterner Taylor) -> keep / rewrite / drop + mood, by a Venice chat model.
Out: old_verdicts.jsonl (one JSON per old line). Resumable."""
import json, os, sys, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from venice import chat, json_items
H = os.path.dirname(os.path.abspath(__file__))
OLD = '/home/user/kyoko-agent/taylor/voice_pod/taylor_lines.tsv'
OUT = f'{H}/old_verdicts.jsonl'
MODEL = os.environ.get('MODEL', 'claude-opus-5-5')
brief = open(f'{H}/brief.md').read()
moods = json.load(open(f'{H}/moods.json'))
mood_txt = '\n'.join(f'- {k}: {v["desc"]}' for k, v in moods.items())
rows = [l.rstrip('\n').split('\t') for l in open(OLD, encoding='utf-8') if l.strip()]
rows = [r for r in rows if r[1] != 'plain']
done = set()
if os.path.exists(OUT):
    done = {json.loads(l)['id'] for l in open(OUT) if l.strip()}
todo = [r for r in rows if r[0] not in done]
ASK = """Below are lines from an OLD version of this dataset, written for an older, sterner, money-worried version of
her with tags like sad, refuse and route. Judge each against the character as described above.

For each line choose:
- "keep": it fits her now. Return it with only the format and spelling rules applied (-ing to -in' on words of two
  or more syllables, "ye" to "ya", no dashes, no trailing "...", no "aight", no "pfft"/"mm-hm"/"hmm", numbers in words).
- "rewrite": the idea or the words are usable but the tone, mood or wording is off (sad, anxious, apologetic, money
  worry, pleading, sulky, cold for no reason, nonsense grammar). Rewrite it into her voice and one of her moods,
  keeping as many of the original words and sounds as you can.
- "drop": it cannot be saved, or it is a near-duplicate of another line in this batch.
Then give the mood of the final line, one of:
{moods}

Reply with a JSON array only, one object per input line, in the same order:
{{"id": "...", "v": "keep|rewrite|drop", "mood": "...", "text": "final line (empty for drop)"}}

Lines (id<TAB>old tag<TAB>text):
{lines}"""


def run(batch):
    u = ASK.format(moods=mood_txt, lines='\n'.join('\t'.join(r) for r in batch))
    items = json_items(chat(MODEL, brief, u, max_tokens=12000, temperature=0.5))
    ids = {r[0] for r in batch}
    return [it for it in items if isinstance(it, dict) and it.get('id') in ids]


B = 60
batches = [todo[i:i + B] for i in range(0, len(todo), B)]
print(len(todo), 'lines in', len(batches), 'batches', flush=True)
with cf.ThreadPoolExecutor(int(os.environ.get('PAR', '6'))) as ex, open(OUT, 'a') as f:
    for n, res in enumerate(ex.map(lambda b: (b, run(b)), batches)):
        b, items = res
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + '\n')
        f.flush()
        print(f'batch {n + 1}/{len(batches)}: {len(items)}/{len(b)}', flush=True)
