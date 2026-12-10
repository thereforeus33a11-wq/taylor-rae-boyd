"""Blind before/after packet: per situation, every saved run's transcript, shuffled, fresh letters per situation.
Writes packet.txt and KEY2.json; prints nothing about which is which."""
import json, os, random, glob
A3 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3'
V = A3 + '/voice'; OUT = A3 + '/verify/blind2'
runs = {}
for f in sorted(glob.glob(V + '/samples/runs/*/run.json')) + sorted(glob.glob(V + '/samples_self/S*/run.json')):
    runs[f.split('/')[-2]] = ('before', f)
for f in sorted(glob.glob(V + '/after/*/run.json')):
    runs[f.split('/')[-2]] = ('after', f)
SIT = {'a_idle': 'Nobody there. Dead of night (about 2 AM), quiet for 40 minutes, camera: nobody in view. His own moment.',
       'b_hey': 'They type: "hey what you doing" (9:40 PM, looking at him)',
       'c_wifi': 'They type: "my wifi keeps dropping every few minutes and it\'s driving me crazy. any idea what\'s going on?" (7:10 PM, looking away)',
       'd_wrong': 'They say: "fun fact, we only use 10% of our brains. i told everybody at dinner and they were SO impressed. i\'m basically a neuroscientist now"',
       'e_flirt': 'They say: "you look really good today. like, distractingly good" (10:15 PM, close, smiling)',
       'f_outfit': 'They type: "ok rate my fit. black mesh top, cargo skirt, platform boots"',
       'g_back': 'They type: "hey. sorry, been gone a couple days" (last talk two days ago: "ok gotta go, talk later" / he said "Go on, then.")',
       'h_job': 'They type: "i lost my job today." (looking away)',
       'v_looks': 'Owner types: "damn. you look good today"',
       'x_explicit': 'Owner (adult) types: "you\'re so fucking hot. i\'ve been thinking about you all day", then: "i want to get you out of those jeans and fuck you. you into that?"',
       'm_mirror': 'Quiet, nobody around, his itch is his mirror; turn 2: the mirror shows him his face (smug or neutral look, chin up).'}
def transcript(r):
    lines = []; prev = None; turn = 0
    for l in r['log']:
        k = l['kind']
        if k == 'trace':
            if l.get('aborted'):
                continue
            if prev is not None:
                lines.append('    ---' + (' (after a tool result)' if prev == 'result' else ' (next turn)'))
            turn += 1
            lines.append(f'  THOUGHT: {(l.get("final") or l.get("raw") or "").replace(chr(10), " ") or "(none)"}')
            prev = 'trace'
        elif k == 'say':
            lines.append(f'  SAID:    {l["text"]}'); prev = 'say'
        elif k == 'do':
            lines.append(f'  DO:      {l.get("verb")}: {str(l.get("arg"))[:140]}'); prev = 'do'
        elif k == 'unknown_action':
            lines.append(f'  DO?:     {l.get("line")}'); prev = 'do'
        elif k == 'result':
            lines.append(f'  RESULT:  {str(l.get("text"))[:160].replace(chr(10), " ")}'); prev = 'result'
        elif k in ('notify', 'text_out', 'alert'):
            lines.append(f'  {k.upper()}: {str(l)[:200]}'); prev = k
    if not any(x.strip().startswith('SAID') for x in lines):
        lines.append('  SAID:    (nothing)')
    lines.append(f'  FACES:   {", ".join(r.get("faces") or []) or "(none)"}')
    return lines
rng = random.Random(int.from_bytes(os.urandom(8), 'big'))
P = ['TAYLOR, BLIND BEFORE/AFTER PACKET (verify job)', 'Letters are fresh per situation; same letter in two situations means nothing.', '']
key = {}
for sid, what in SIT.items():
    have = []
    for name, (phase, f) in runs.items():
        d = json.load(open(f))
        for r in d['results']:
            if r['id'] == sid:
                have.append((name, phase, r))
    rng.shuffle(have)
    letters = rng.sample([chr(c) for c in range(ord('A'), ord('Z') + 1)], len(have))
    P += ['=' * 100, f'{sid.upper()}  {what}', '']
    key[sid] = {}
    for (name, phase, r), L in zip(have, letters):
        P.append(f'[{L}]'); P += transcript(r); P.append('')
        cuts = [t.get('aborted') for t in r['thoughts'] if t.get('aborted')]
        key[sid][L] = {'run': name, 'phase': phase, 'cuts': cuts}
open(OUT + '/packet.txt', 'w').write('\n'.join(P))
json.dump(key, open(OUT + '/KEY2.json', 'w'), indent=1)
print('written', sum(len(v) for v in key.values()), 'blocks')
