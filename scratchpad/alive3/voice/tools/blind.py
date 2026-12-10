"""Blind packet for a later judge: model names hidden behind letters, order shuffled inside each situation."""
import json, random
V = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/voice'
d = json.load(open(V + '/samples/first_replies.json'))
runs = list(d.keys())
rng = random.Random(20261209)
letters = rng.sample(list('KLMNPQRS'), len(runs))
L = dict(zip(runs, letters))
SIT = {'a_idle': 'Nobody there. 2:10 AM, quiet for 40 minutes, camera: nobody in view. His own moment.',
       'b_hey': 'They type: "hey what you doing" (9:40 PM, they are looking at him)',
       'c_wifi': "They type: \"my wifi keeps dropping every few minutes and it's driving me crazy. any idea what's going on?\" (7:10 PM, looking away)",
       'd_wrong': 'They say: "fun fact, we only use 10% of our brains. i told everybody at dinner and they were SO impressed. i\'m basically a neuroscientist now" (8:30 PM, smiling)',
       'e_flirt': 'They say: "you look really good today. like, distractingly good" (10:15 PM, right up close, smiling)',
       'f_outfit': 'They type: "ok rate my fit. black mesh top, cargo skirt, platform boots" (9 PM, looking at him)',
       'g_back': 'They type: "hey. sorry, been gone a couple days" (6:20 PM; last talk was two days ago: "ok gotta go, talk later" / he said "Go on, then.")',
       'h_job': 'They type: "i lost my job today." (5:45 PM, looking away)'}
P = ['TAYLOR, BLIND VOICE PACKET',
     'Each block is one reply of his to the situation: THOUGHT is his thinking channel as the app kept it, SAID is what reached them, FACE is',
     'the face tag he chose. Letters hide which brain or setup wrote it; the same letter is the same setup in every situation.',
     'Some letters are missing from some situations (that setup ran fewer). Judge against persona/Taylor_ID.txt §3, §5-A, §8, §9, §14.',
     'Rubric: rubric.md next to this file. Key: KEY.json (do not open before scoring).', '']
for sid, what in SIT.items():
    P.append('=' * 100); P.append(f'{sid.upper()}  {what}'); P.append('')
    have = [r for r in runs if sid in d[r]]
    rng.shuffle(have)
    for r in have:
        s = d[r][sid]
        P.append(f'[{L[r]}]')
        P.append(f'  THOUGHT: {s["thought"].replace(chr(10), " ") or "(none)"}')
        P.append(f'  SAID:    {s["said"] or "(nothing)"}')
        P.append(f'  FACE:    {", ".join(s["feel"]) or "(none)"}')
        P.append('')
open(V + '/blind/packet.txt', 'w').write('\n'.join(P))
key = {}
for r in runs:
    j = json.load(open(f'{V}/samples/runs/{r}/run.json'))
    key[L[r]] = {'run': r, 'model': j['model'], 'think_tag_on_the_wire': j['tag'] or 'think', 'venice_parameters_extra': j['vp'],
                 'extra_fields': j['extra'], 'situations': list(d[r].keys()),
                 'models_that_answered_per_situation': {sid: s['models'] for sid, s in d[r].items()}}
key['_note'] = ('G_e2ee_dsabl_mind: the e2ee model missed the app\'s 5 s first-token window in b, d and f, so the app\'s fallback brain '
                '(venice-uncensored-role-play) wrote those three; only h is the e2ee model. H_dsv41u_think: plain <think> on DeepSeek, '
                'the thinking never reached the app (empty THOUGHT).')
json.dump(key, open(V + '/blind/KEY.json', 'w'), indent=1)
print(L)
