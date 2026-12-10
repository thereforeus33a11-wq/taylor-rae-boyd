"""Editing pass over the chosen lines (not the Tatoeba plain ones): a Venice model flags lines that are off-character,
in the wrong mood, awkward to say, unclear, or repetitive, and proposes a fix. Out: review.jsonl. Resumable."""
import json, os, sys, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from venice import chat, json_items
H = os.path.dirname(os.path.abspath(__file__))
OUT = f'{H}/review.jsonl'
brief = open(f'{H}/brief.md').read()
moods = json.load(open(f'{H}/moods.json'))
mood_txt = '\n'.join(f'- {k}: {v["desc"]}' for k, v in moods.items())
src = [l.rstrip('\n').split('\t') for l in open(f'{H}/taylor_lines_v2_src.tsv', encoding='utf-8')]
rows = [r for r in src if r[3] not in ('plain', 'canon')]
done = {json.loads(l)['id'] for l in open(OUT)} if os.path.exists(OUT) else set()
todo = [r for r in rows if r[0] not in done]
ASK = """You are the editor of this dataset. Check every line below against the character, her rules and the mood it
is tagged with. The moods:
{moods}

For each line reply with ONE object:
- {{"id": "...", "ok": true}} if it is good as it is.
- {{"id": "...", "fix": "corrected line", "mood": "..."}} if it is off: wrong for her (sounds like an assistant, a
  narrator, a sad or anxious or apologetic or needy person, a cartoon hillbilly, or a different character), wrong
  mood for its tag (then either fix the words or change the mood), awkward or confusing to say aloud, grammar so
  broken it is unclear, more than two signature words, a pet name in an irritated or dead-serious line, or it breaks
  a format rule. Keep the fix close to the original words and the same length, in her voice.
- {{"id": "...", "drop": true}} only if it cannot be saved.
Be strict about character and mood, light about style. Reply with a JSON array only, same order.

Lines (id<TAB>mood<TAB>text):
{lines}"""


def run(batch):
    u = ASK.format(moods=mood_txt, lines='\n'.join(f'{r[0]}\t{r[1]}\t{r[2]}' for r in batch))
    items = json_items(chat('claude-opus-5-5', brief, u, max_tokens=10000, temperature=0.3))
    ids = {r[0] for r in batch}
    return batch, [it for it in items if isinstance(it, dict) and it.get('id') in ids]


B = 70
batches = [todo[i:i + B] for i in range(0, len(todo), B)]
print(len(todo), 'lines,', len(batches), 'batches', flush=True)
with cf.ThreadPoolExecutor(6) as ex, open(OUT, 'a') as f:
    for n, (b, items) in enumerate(ex.map(run, batches)):
        for it in items: f.write(json.dumps(it, ensure_ascii=False) + '\n')
        f.flush(); print(f'{n + 1}/{len(batches)}: {len(items)}/{len(b)}', flush=True)
