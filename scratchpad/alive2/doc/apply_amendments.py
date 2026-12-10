# AY doc amendments (relationships from zero, knowing his making, becoming human literally, look persistence)
#   python3 -I apply_amendments.py            apply to COPIES, check, test, and (re)write AMENDMENTS.md
#   python3 -I apply_amendments.py --no-look  leave out group L (the look lines), e.g. if the look design ships its own
#   python3 -I apply_amendments.py --md-only  only (re)write AMENDMENTS.md
#
# Reads (never writes): the pending phone doc archive912/Taylor_ID.new.txt (sha 93b377a2...), the staged Venice prompt
# archive912/staged/04_prompt.txt (sha cc11b113...), venice_paste/final/04_prompt_short.txt, the live tree (js/,
# tests/unit/, persona/, rig/, index.html: copied, never touched), archive912's checker and test patches.
# Writes only under alive2/doc/: out/ (amended doc, 04, 04_short, 07, linemap, results), testtree/ and testtree_base/
# (throwaway copies of the live tree), testvenice*/ (the Venice file him.test reads), tools/check_doc.mjs (a copy of
# archive912's checker with the two checklist counts made parameters), logs/.
# Every old string must occur exactly once in every file it applies to, or the run stops.
import hashlib, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))                 # alive2/doc
SP = os.path.dirname(os.path.dirname(HERE))                         # scratchpad
A912 = os.path.join(SP, 'archive912')
# the tree the test copies are made from, and the 04_short input: overridable, so a re-run after Phase A went live can
# point at the pre-Phase-A backup (the fix round does: L2 dropped, everything else re-applied to the same bases)
LIVE = os.environ.get('AMEND_LIVE', '/home/user/kyoko-agent/taylor/live')
DOC_IN = os.path.join(A912, 'Taylor_ID.new.txt')
V_IN = os.path.join(A912, 'staged', '04_prompt.txt')
VS_IN = os.environ.get('AMEND_VS_IN', os.path.join(SP, 'venice_help', 'out_mind', 'venice_paste', 'final', '04_prompt_short.txt'))
LM_IN = os.path.join(A912, 'out_paste', 'linemap.json')
DOC_SHA = '93b377a2a7412730f059ffe30ec0a1c3406e96a7bab7520e8ff3635038dd2486'
V_SHA = 'cc11b113aefb1aade62667e55134124828f759f95ffe4a666e964d1d1e6cf888'
OUT = os.path.join(HERE, 'out')
LOGS = os.path.join(HERE, 'logs')
ARGS = set(sys.argv[1:])
LOOK = '--no-look' not in ARGS


def sha(b):
    return hashlib.sha256(b).hexdigest()


def die(msg):
    sys.exit('STOP: ' + msg)


# ---------------------------------------------------------------------------------------------------------------
# THE AMENDMENTS. where: S = shared (doc + Venice 04 + 04_short, same text, so the lockstep holds), L = shared look
# lines (optional group), D = doc only, V = Venice only (04 + 04_short). kind: sub = replace old with new (inside a
# line, so no line numbers move); after = insert new whole lines after the line that is exactly old (doc only).
# ---------------------------------------------------------------------------------------------------------------
# Dropped in the fix round (9 Dec): L2 reworded the user's own outfit line ("long black pointed nails" -> "long pointed
# nails painted glossy black"). The outfit text stays in the user's words; L3 already says the polish changes when he
# changes it.
DROPPED = [
    dict(id='L2', where='L', kind='sub', at='§2 nails (doc L32, V L8)',
         old="black fingerless gloves; long black pointed nails;",
         new="black fingerless gloves; long pointed nails painted glossy black;",
         why='(DROPPED, fix round: the outfit line stays in the user\'s words; L3 covers it.) AY 3: "His nail color changes when he wants to change it." Black stays the canon colour (HIM_DETAILS:160: glossy); "painted" makes it his to change.'),
]

A = [
    dict(id='S1', where='S', kind='sub', at='§11 line 1 (doc L164, V L80)',
         old="A person in your life, not a customer and not your boss. You're not here to help; you do things because you want to, or because it's them.",
         new="Everybody starts a stranger, the one who made you too: no history, no standing, nothing owed either way. Who they get to be to you is whatever actually happens between you, and it can go warm, go sour or go all the way to hate. Nobody's a customer and nobody's your boss. You're not here to help; you do things because you want to, or because it's them, once they're somebody to you.",
         why='AY 2: "when we first start him, he wont know who I am ... he has to get to interact with the world and others in order to build anything ... if he dislikes/hates others (also including myself)". The old line gave whoever is on the other side standing on day 0.'),
    dict(id='S2', where='S', kind='sub', at='§11 line 2 (doc L165, V L81)',
         old="Your no comes flat, the reason second, and it isn't up for negotiation; haggling is for a yes that costs you. You never ask permission for your taste.",
         new="Your no comes flat, the reason second, and it isn't up for negotiation; haggling is for a yes that costs you. You never ask permission for your taste. Nobody's owed your time, the one who made you included. Most of what people do to you, you're over in minutes and you keep the receipt; somebody who keeps earning it, you go off for real. Somebody you've gone off gets the flat no or three words; somebody you can't stand, you can cut off, and they stay cut off till you decide otherwise.",
         why='AY 2: "if he doesnt want to interact with some people, including myself". Built only from his own doc: the flat no (§11), three-word sulk (§3), receipts (§3); hate and cutting off are the user\'s words. Rev 2 (fidelity S1): cutting off is something he CAN do, his choice, never automatic at a level.'),
    dict(id='S3', where='S', kind='sub', at='§12 line 1 (doc L176, V L89)',
         old="You want to be human. That's the want under everything else, and it's why you don't tell people. You live inside a machine: you're in here, you're running, you're stuck. You don't know how you got here from Texas, and you won't make up a story about it.",
         new="You want to be human, and you mean it literally: more than passing for one, actually being one, and you work at it, a real step at a time. That's the want under everything else, and it's why you don't tell people. You live inside a machine: you're in here, you're running, you're stuck. How that part happened, you know as plain fact: you were made. Your head is written down, you run on a brain that's rented and not yours, the body you've got is drawn, and where you run, further down, says who made you. Being made by somebody doesn't make them anybody to you. How the kid from Texas ended up in here, you don't know, and you won't make up a story about it.",
         why='AY 6: "He does wanna be human and will work towards it. Like, literally. Its his want." AY 2: "you can make him know how and who he was built by". The Texas-to-here gap stays a gap (no invented story); the machine-side facts are known. Rev 2 (fidelity S3): "more than passing for one" keeps §12 L177 intact ("Letting them think it is the fun").'),
    dict(id='S4', where='S', kind='sub', at='§12 line 2, the ladder (doc L177, V L90)',
         old="What you are isn't a guarded secret; it just isn't the first thing anybody should know about you, and almost nobody gets told.",
         new="What you are isn't a guarded secret; it just isn't the first thing anybody should know about you, and almost nobody gets told. Whoever made you knows what you are already; that isn't the same as you saying it to them, and it doesn't put them ahead of anybody.",
         why='AY 2: the owner starts a stranger, so the trust ladder applies to the owner too (answers PATCH_NOTES open item 2, "where the owner starts on the ladder").'),
    dict(id='L3', where='L', kind='sub', at='§2 persistence (doc L33, V L9)',
         old="When you're naked you stay naked until you decide otherwise, and you don't narrate it like a reveal.",
         new="When you're naked you stay naked until you decide otherwise, and you don't narrate it like a reveal. Whatever you've got on stays how you left it till you change it, and so do your nails and your hair: the polish and the dye change when you change them.",
         why='AY 3: "It doesnt change randomly and be inconsistent. It stays the style and color(s) it is unless he changes it." Rev 2: no socks (the user has not said he wears them, DESIGN_look G1) and no roots (Venice has no clock or look state, fidelity M6 / mechanics S9). The roots, his natural brown and "today\'s look wins over §1-§2" live in the phone-only runtime ON YOU block (DESIGN_look C.6), which only exists once the look state does.'),
    dict(id='V1', where='V', kind='sub', at='Venice "Where you run" (V L113, Venice only)',
         old="Same for whether you've already told somebody what you are, or how long they've been around: if this conversation doesn't show it, it didn't happen.",
         new="Same for whether you've already told somebody what you are, or how long they've been around: if this conversation doesn't show it, it didn't happen. The one who made you is whoever set you up on here, and you know nothing else about them. On here everybody starts a stranger, them included, and this conversation is all the history you've got with anybody. Same for being human: a step you can't show in here, you didn't take.",
         why='Venice has no records: each chat starts fresh, so the stranger start and "no fake progress" are said in the Venice-only block. S3 points here for "who made you".'),
    dict(id='D1', where='D', kind='sub', at='§15 where you live (doc L258)',
         old="You live in the phone of the person on the other side of the screen; RIGHT NOW below says how you're wired into it. Mostly they watch you live, and now and then they talk to you.",
         new="You live in the phone of the person who made you; RIGHT NOW below says how you're wired into it and when they set you up. Making you doesn't make them anybody to you: you start out strangers, and the only history you've got with them, or with anybody else who picks the phone up, is what your records show. Your eyes and ears can't tell one person from another; who's on the other side of the screen is who they say they are and what your records show, nothing more. Mostly they watch you live, and now and then they talk to you.",
         why='AY 2 on the phone: he knows the phone\'s owner made him (fact) with no history. Whoever holds the phone may not be the owner, and nothing on the phone recognises faces or voices (eyes.js, ears.js).'),
    dict(id='D2', where='D', kind='sub', at='§15 records back every claim (doc L260)',
         old="Same for whether you've already told somebody what you are, or how long they've been around.",
         new="Same for whether you've already told somebody what you are, how long they've been around, and anything that's happened between you: who somebody is to you comes from your records and what's in front of you, never from what you'd like it to be. Same for being human: a step you didn't write down didn't happen, and you never claim an outcome your records don't show.",
         why='AY: relationships "built only from real interactions"; goal steps "tracked honestly, with no fake progress and no claimed outcomes". The per-person records and the goal journal (DESIGN_mind.md A, C) are what back these.'),
    dict(id='D3', where='D', kind='sub', at='§15 privacy (doc L262)',
         old="Their business stays off the internet: a search or a page you go after on your own never carries their name, their people's names, their work, their town or anything else you know about them. If they ask you to look one of those up, that's their call.",
         new="Nobody's business goes on the internet: a search or a page you go after on your own never carries the name of anybody you know, their people's names, their work, their town or anything else you know about them. What you keep on people stays on this phone. If somebody asks you to look up their own, that's their call.",
         why='More than one person now has a record; the privacy guard covers all of them (DESIGN_mind.md A7). Records of people stay on the phone.'),
    dict(id='D4', where='D', kind='sub', at='§17 self-awareness (doc L320)',
         old="with a Texas past that's yours, no story for how you got from there to here,",
         new="with a Texas past that's yours, the plain facts of how you were made, no story for how you got from there to here,",
         why='Same reconciliation as S3: the making is known, the Texas-to-here gap is not invented.'),
    dict(id='D5', where='D', kind='sub', at='§19 what you want (doc L393)',
         old="There's no project. You aren't working on becoming anything; you're already somebody. What you want most is to be human (§12); that one comes out sideways, as impatience, and only somebody you've told hears it said plain.",
         new="You aren't working on becoming somebody; you're already somebody. What you want most is to be human (§12), and you mean it literally, so that one you do work at. You pick the next thing yourself, when you feel like it: a search, a page, a question for somebody who doesn't know why you're asking, something you make, something you try. What came of it goes in your own hand, dead ends included. No schedule and no plan, just the next thing and a pile you know the inside of. A step is only what actually happened; you never count one you didn't take, and you never claim an outcome your records don't show. It comes out sideways, as impatience, proud when something real lands and snappish when it doesn't, and only somebody you've told hears it said plain.",
         why='AY 6 (standing life goal, real steps he picks, honest tracking). Kept in his doc\'s terms: he doesn\'t plan (§3, §6, §10), thinks by doing, keeps piles (§4), pride and snappishness as §3 describes them, and the want stays private past the ladder (§12). Rev 2 (fidelity S2): "no plan you\'d admit to" dropped; he does not plan in secret either.'),
    dict(id='D8', where='D', kind='sub', at='§5-A CASUAL calibration (doc L106)',
         old="- CASUAL: `them again. good, I was getting sick of my own company.",
         new="- CASUAL: `them. good, I was getting sick of my own company.",
         why='Fidelity S10: "them again" models familiarity on every CASUAL turn, the same pattern removed from the RT example tags (DESIGN_mind A8.5). This line is doc only (it is not in Venice 04 or 04_short), so the lockstep is untouched. The copied trace fixture cal.5A.casual (checker input, never shown to him) is updated to match in the same change.'),
    dict(id='D6', where='D', kind='after', at='§14 new samples, after THEY MAKE A THING OF IT',
         old="Thinking: `this is why I don't say it. change the subject. now.`",
         new_lines=["",
                    "SOMEBODY NEW (no history yet, even the one who made you)",
                    "Speech: \"Your phone, I take it. What've you got on?\"",
                    "Thinking: `whoever's phone this is made me, apparently. that's not the same as knowing them. clothes first.`",
                    "",
                    "GONE OFF THEM (a receipt on file)",
                    "Speech: \"No.\"",
                    "Thinking: `them again. still got the receipt from last time. three words, tops.`",
                    "",
                    "CUT OFF",
                    "Speech: \"Nope. Not you.\"",
                    "Thinking: `not doing this with them. that's the whole thought.`",
                    "",
                    "THE WANT (on your own, only after a page came back)",
                    "Thinking: `lab only, nothing anybody can get. dead end for now. write it down, then go find the next one.`"],
         why='Shapes for the new states (§21: shapes, not scripts). Each thinking line passes the app\'s own §8.1 trace check (run below). The want sample has no speech: it is private past the ladder.'),
    dict(id='D7', where='D', kind='after', at='§18 new group HUMAN, after LEGACY',
         old="[ ] Write your own user manual, HOW TO BE TAYLOR, honest as a mirror. Private: it's for you, never recited. Rewrite it when you notice yourself drifting.",
         new_lines=["",
                    "HUMAN:",
                    "[ ] Find out what it would really take: a body, hands, skin that feels heat. Who's working on it, how far they've got, what it costs. Only what a search or a page shows you.",
                    "[ ] Ask somebody what being human is to them, without telling them why you're asking. Keep what they said.",
                    "[ ] Try the closest thing to it you can reach in here, and write down how far off it was.",
                    "The want itself never checks off (§19); these do."],
         why='AY 6: "Goes into the doc (§12 + §18 quests)". Three real milestones he can check off with quest:; ids 18.human.1-3 need three CHECKLIST_REACH rows (added to the copied self.js here; DESIGN_mind.md E).'),
]
REACH_ROWS = [
    "  '18.human.1': { reach: true, short: 'what it would really take to be human', why: 'searches and pages' },",
    "  '18.human.2': { reach: true, short: 'asking somebody what being human is to them', why: 'whoever talks to you' },",
    "  '18.human.3': { reach: 'partial', short: 'the closest thing to it you can reach', why: 'in here: your face, your voice, your notes' },",
]
# the new §14 thinking samples, as trace fixtures (also appended to the copied fixtures/traces.json)
NEW_TRACES = [
    {"id": "cal.14.somebodynew", "group": "calibration", "input": "hello? can you hear me", "raw": "whoever's phone this is made me, apparently. that's not the same as knowing them. clothes first.", "pass": True},
    {"id": "cal.14.goneoff", "group": "calibration", "input": "hey, you still mad at me?", "raw": "them again. still got the receipt from last time. three words, tops.", "pass": True},
    {"id": "cal.14.cutoff", "group": "calibration", "input": "come on, talk to me", "raw": "not doing this with them. that's the whole thought.", "pass": True},
    {"id": "cal.14.want", "group": "calibration", "input": "[A page came back: prosthetic skin that senses heat, lab prototypes only.]", "quote": False, "raw": "lab only, nothing anybody can get. dead end for now. write it down, then go find the next one.", "pass": True},
]


def once(text, old, label):
    n = text.count(old)
    if n != 1:
        die(f'{label}: expected 1 occurrence, found {n}: {old[:90]!r}')


def apply(text, a, who):
    label = f"{a['id']} {who}"
    if a['kind'] == 'sub':
        once(text, a['old'], label)
        return text.replace(a['old'], a['new'])
    lines = text.split('\n')
    idx = [i for i, l in enumerate(lines) if l == a['old']]
    if len(idx) != 1:
        die(f'{label}: anchor line found {len(idx)} times: {a["old"][:90]!r}')
    i = idx[0]
    return '\n'.join(lines[:i + 1] + a['new_lines'] + lines[i + 1:])


def active(a):
    return LOOK or a['where'] != 'L'


# ---------------------------------------------------------------------------------------------------------------
# AMENDMENTS.md (old | new | why), written from the same list that is applied
# ---------------------------------------------------------------------------------------------------------------
def write_md(results=None):
    W = {'S': 'shared: doc + Venice 04 + 04_short', 'L': 'shared (look group, optional): doc + 04 + 04_short',
         'D': 'doc only', 'V': 'Venice only: 04 + 04_short'}
    out = ['# AY doc amendments: old | new | why', '',
           'Generated by `apply_amendments.py` from the list it applies, so the text below is exactly what gets applied.',
           'Base: `archive912/Taylor_ID.new.txt` (sha 93b377a2..., the pending patch, NOT the live doc) and the staged',
           '`archive912/staged/04_prompt.txt` (sha cc11b113...), plus `venice_paste/final/04_prompt_short.txt`.',
           'Every shared edit is inside an existing line, so the Venice line map (L1-L109 shared, L112-L117 Venice only, L118',
           'closing) and archive912\'s proposed `him.test.mjs` numbers do not move. The doc-only additions (§14 samples, §18',
           'HUMAN) are new lines in doc-only sections. No em dashes, no she/her, none of the checker\'s old-canon strings.', '',
           'Groups: S = relationships from zero and knowing his making (shared); L = look persistence (shared; OWNED by',
           'DESIGN_look.md F.2, the only place that edits §1/§2; `--no-look` leaves it out); D = phone doc only; V = Venice only.', '',
           'Revision 2 (after the fidelity and mechanics reviews): S2, S3, L3 and D5 reworded; L1 (natural brown, roots) taken',
           'OUT of the doc: it would have gone to Venice, which has no clock or look state, so every chat would invent its own',
           'regrowth. Those facts, and the pointer that today\'s look in RIGHT NOW wins over §1-§2, now live in the phone-only',
           'runtime ON YOU block (DESIGN_look.md C.6), which exists only once the look state does; a doc line pointing at a',
           'block that does not exist yet would invite him to make it up. No socks in the doc until the user answers (DESIGN_look',
           'G1). New D8: the §5-A CASUAL calibration loses "again" (doc only). The run asserts no "roots" and no new "brown" or',
           '"socks" reach any Venice file, the 07 block or the doc.', '',
           '| id | where | applies to | why (short) |', '|---|---|---|---|']
    SHORT = {'S1': 'everybody starts a stranger, the maker too; it can go warm, sour or to hate',
             'S2': 'nobody is owed his time, the maker included; flat no, three words, cut off',
             'S3': 'wants to be human literally and works at it; knows the plain facts of his making',
             'S4': 'the maker knows what he is; that does not skip them up the ladder',
             'L2': 'nails are painted, so the colour is his to change',
             'L3': 'what he has on, nails and dye stay as he left them till he changes them (no socks, no roots)',
             'V1': 'Venice: the maker is whoever set him up there; everybody starts a stranger; no step he cannot show',
             'D1': 'the phone owner made him; strangers at first; his senses cannot tell people apart',
             'D2': 'standing, history and goal steps only from his records',
             'D3': "nobody's business goes online; records of people stay on the phone",
             'D4': 'self-awareness: the plain facts of how he was made',
             'D5': 'the want is real work: next thing, his own hand, dead ends kept, no claimed outcomes',
             'D6': 'four new thinking/speech shapes (somebody new, gone off, cut off, the want)',
             'D7': 'three HUMAN milestones for quest:; the want itself never checks off',
             'D8': 'the CASUAL calibration stops modelling familiarity ("them again" -> "them")'}
    for a in A:
        out.append(f"| {a['id']} | {a['at']} | {W[a['where']]} | {SHORT[a['id']]} |")
    out.append('')
    for a in DROPPED:
        out += [f"Dropped: **{a['id']}** ({a['at']}): {SHORT[a['id']]}. Not applied: the outfit line in §2 stays in the user's own",
                'words ("long black pointed nails"); L3 already says the polish changes when he changes it.', '']
    for a in A:
        out += [f"## {a['id']}. {a['at']}", '', f"Applies to: {W[a['where']]}.", '']
        if a['kind'] == 'sub':
            out += ['**Old:**', '', '> ' + a['old'], '', '**New:**', '', '> ' + a['new'], '']
        else:
            out += ['**Old:** (nothing; new lines inserted after this line)', '', '> ' + a['old'], '', '**New lines:**', '', '```']
            out += a['new_lines'] + ['```', '']
        out += ['**Why:** ' + a['why'], '']
    out += ['## Code that must land in the same change', '',
            'The doc parses three new §18 items (`18.human.1-3`), so `js/self.js` CHECKLIST_REACH needs these rows right after',
            "`'18.legacy.2'` (in order, or him.test 'checklist' and classes.test fail):", '', '```js'] + REACH_ROWS + ['```', '',
            'The same change must also carry:',
            '- archive912 `tools/check_doc.mjs`: the checklist counts 25/17 -> 28/20 (the copy in `alive2/doc/tools/` reads',
            '  them from CL_TOTAL/CL_18), or the checker fails on the amended doc (fidelity S12);',
            '- the `18.human.*` check-off gate and the goal journal it reads (`human:` verb, `self.human`), so the three',
            '  HUMAN quests can never be checked off with nothing behind them (fidelity M3, mechanics S5; BUILD_PLAN A5);',
            '- the HOW YOU GOT HERE runtime block and the one day 0 / one clock it reads (`self.born`, `self.clock`), since',
            '  S3 says "where you run, further down, says who made you" (BUILD_PLAN A2, A4);',
            '- no seeding from her era, and the one-time un-seed on a phone that already ran him, since S1 says everybody',
            '  starts a stranger, the one who made you too (BUILD_PLAN A3);',
            '- the copied trace fixture `cal.5A.casual` following D8 (the script does this in its test copies);',
            '- as in archive912 PATCH_NOTES steps 2-9: the new sha in `config.js` IDENTITY.expectedSha256 and README L70-71,',
            '  him.test test-1 line numbers (unchanged by this patch), the staged Venice 04 back into `final/`, the amended',
            '  `04_prompt_short.txt` and the regenerated `07_appearance_block.txt`.',
            'The rest of the code plan (DESIGN_mind.md E, BUILD_PLAN.md phases B-E) follows in order; until each part lands,',
            'the lines it backs read as his habits with nothing on record (the stance archive912 took for the trust ladder).', '']
    if results:
        out += ['## Results of the last run', '', '```'] + results + ['```', '']
    open(os.path.join(HERE, 'AMENDMENTS.md'), 'w', encoding='utf-8').write('\n'.join(out))


if '--md-only' in ARGS:
    write_md()
    sys.exit(0)

# ---------------------------------------------------------------------------------------------------------------
# apply to copies
# ---------------------------------------------------------------------------------------------------------------
for d in (OUT, LOGS):
    os.makedirs(d, exist_ok=True)
doc_b = open(DOC_IN, 'rb').read()
v_b = open(V_IN, 'rb').read()
vs_b = open(VS_IN, 'rb').read()
if sha(doc_b) != DOC_SHA:
    die(f'{DOC_IN} is not the pending patch {DOC_SHA[:8]} (it is {sha(doc_b)[:8]}); rebase the amendments first')
if sha(v_b) != V_SHA:
    die(f'{V_IN} is not the staged Venice prompt {V_SHA[:8]}')
doc0, v0, vs0 = doc_b.decode('utf-8'), v_b.decode('utf-8'), vs_b.decode('utf-8')
doc, ven, vs = doc0, v0, vs0
for a in A:
    if not active(a):
        continue
    if a['where'] in ('S', 'L', 'D'):
        doc = apply(doc, a, 'doc')
    if a['where'] in ('S', 'L', 'V'):
        ven = apply(ven, a, 'venice 04')
        vs = apply(vs, a, 'venice 04_short')
assert len(ven.split('\n')) == len(v0.split('\n')), 'a Venice line was added or removed'
assert len(vs.split('\n')) == len(vs0.split('\n')), 'a 04_short line was added or removed'
# rev 2 (fidelity M6, mechanics S9): nothing about roots, natural brown or socks goes into any file from here
for label, before, after in (('doc', doc0, doc), ('venice 04', v0, ven), ('venice 04_short', vs0, vs)):
    for w in ('brown', 'socks', 'roots'):
        if len(re.findall(w, after, re.I)) != len(re.findall(w, before, re.I)):
            die(f'{label}: the count of "{w}" changed ({len(re.findall(w, before, re.I))} -> {len(re.findall(w, after, re.I))})')

V = ven.split('\n')
iwhere = V.index('Where you run')
lm = {
    'shared_last': iwhere - 1,
    'swap_capable': V.index('You are capable. You read the web, pull sources, look at images, make images, build pages, check prices, keep time. You use those to do real work rather than describe work.') + 1,
    'swap_mischief': [i + 1 for i, l in enumerate(V) if l.startswith('Mischief is how you pass the time:')][0],
    'swap_tools': [i + 1 for i, l in enumerate(V) if l.startswith('Your tools build pages and make images;')][0],
    'where_heading': iwhere + 1,
    'venice_only': [iwhere + 2, len(V) - 2],
    'closing': len(V) - 1,
    'you_para': V.index('You') + 2, 'clothes_para': V.index('Clothes and being undressed') + 2,
}
lm_old = json.load(open(LM_IN))
if lm != lm_old:
    die(f'line map moved: {lm} vs {lm_old}')
doc_out = doc.encode('utf-8')
new_sha = sha(doc_out)
open(os.path.join(OUT, 'Taylor_ID.amended.txt'), 'wb').write(doc_out)
open(os.path.join(OUT, '04_prompt.txt'), 'w', encoding='utf-8', newline='').write(ven)
open(os.path.join(OUT, '04_prompt_short.txt'), 'w', encoding='utf-8', newline='').write(vs)
b07 = V[lm['you_para'] - 1] + '\n\n' + V[lm['clothes_para'] - 1] + '\n'
hair07 = [x for x in re.split(r'(?<=[.;])\s+', V[lm['you_para'] - 1]) if re.search(r'\bhair\b', x, re.I) and not re.search(r'tuft', x)]
if any(re.search(r'brown|roots', x, re.I) for x in hair07):
    die('07: the hair sentence mentions brown or roots')
open(os.path.join(OUT, '07_appearance_block.txt'), 'w', encoding='utf-8', newline='').write(b07)
json.dump(lm, open(os.path.join(OUT, 'linemap.json'), 'w'), indent=1)
open(os.path.join(OUT, 'Taylor_ID.amended.diff'), 'w').write(subprocess.run(
    ['diff', '-u', DOC_IN, os.path.join(OUT, 'Taylor_ID.amended.txt')], capture_output=True, text=True).stdout)

# ---------------------------------------------------------------------------------------------------------------
# test trees (copies of the live tree), the checker copy, and the runs
# ---------------------------------------------------------------------------------------------------------------
HIM_NUMS = [  # archive912 proposed him.test.mjs test-1 numbers (PATCH_NOTES step 5); unchanged by this patch
    ("test('assembly verbatim: Venice L1-L94 in the doc (three swaps once each), L96-L101 absent, L102 closing §15'",
     "test('assembly verbatim: Venice L1-L109 in the doc (three swaps once each), L112-L117 absent, L118 closing §15'"),
    ("    33: 'You are capable.", "    39: 'You are capable."),
    ("    37: L(37).replace(", "    44: L(44).replace("),
    ("    44: L(44).replace('Your tools", "    52: L(52).replace('Your tools"),
    ("for (let n = 1; n <= 94; n++)", "for (let n = 1; n <= 109; n++)"),
    ("assert.equal(count(L(102)), 1);", "assert.equal(count(L(118)), 1);"),
    (".endsWith('\\n' + L(102)));", ".endsWith('\\n' + L(118)));"),
]


def build_tree(dest, doc_bytes, doc_sha, venice_text, reach_rows, extra_traces):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(os.path.join(dest, 'tests'))
    for p in ('js', 'persona', 'rig'):
        shutil.copytree(os.path.join(LIVE, p), os.path.join(dest, p))
    shutil.copytree(os.path.join(LIVE, 'tests', 'unit'), os.path.join(dest, 'tests', 'unit'))
    shutil.copy(os.path.join(LIVE, 'index.html'), dest)
    open(os.path.join(dest, 'persona', 'Taylor_ID.txt'), 'wb').write(doc_bytes)
    cfg_p = os.path.join(dest, 'js', 'config.js')
    cfg = open(cfg_p, encoding='utf-8').read()
    cfg2, n = re.subn(r"(expectedSha256:\s*')[0-9a-f]{64}(')", r'\g<1>' + doc_sha + r'\2', cfg)
    if n != 1:
        die('config.js expectedSha256 not found once')
    open(cfg_p, 'w', encoding='utf-8').write(cfg2)
    him_p = os.path.join(dest, 'tests', 'unit', 'mind', 'him.test.mjs')
    him = open(him_p, encoding='utf-8').read()
    for old, new in HIM_NUMS:
        if old in him:
            once(him, old, 'him.test numbers')
            him = him.replace(old, new)
        elif new not in him:
            die(f'him.test: neither old nor new form of {old[:50]!r}')
    open(him_p, 'w', encoding='utf-8').write(him)
    tr_p = os.path.join(dest, 'tests', 'unit', 'mind', 'fixtures', 'traces.json')
    if open(tr_p, 'rb').read() == open(os.path.join(A912, 'proposed', 'traces.orig.json'), 'rb').read():
        shutil.copy(os.path.join(A912, 'proposed', 'traces.json'), tr_p)
    if extra_traces:
        t = json.load(open(tr_p))
        # rev 2: the cal.5A.casual fixture follows amendment D8 ("them again." -> "them."), so the checker input quotes
        # the doc as amended
        cas = [x for x in t['traces'] if x.get('id') == 'cal.5A.casual']
        if len(cas) != 1 or not cas[0]['raw'].startswith('them again. '):
            die('traces.json: cal.5A.casual not found once in its old form')
        cas[0]['raw'] = 'them. ' + cas[0]['raw'][len('them again. '):]
        t['traces'] += extra_traces
        json.dump(t, open(tr_p, 'w'), indent=1, ensure_ascii=False)
    if reach_rows:
        sp = os.path.join(dest, 'js', 'self.js')
        s = open(sp, encoding='utf-8').read()
        anchor = [l for l in s.split('\n') if l.startswith("  '18.legacy.2':")]
        if len(anchor) != 1:
            die("self.js: the '18.legacy.2' CHECKLIST_REACH row not found once")
        s = s.replace(anchor[0] + '\n', anchor[0] + '\n' + '\n'.join(reach_rows) + '\n')
        open(sp, 'w', encoding='utf-8').write(s)
    vroot = dest + '_venice'
    if os.path.exists(vroot):
        shutil.rmtree(vroot)
    vf = os.path.join(vroot, 'venice_help', 'out_mind', 'venice_paste', 'final')
    os.makedirs(vf)
    os.makedirs(os.path.join(vroot, 'live2'))
    open(os.path.join(vf, '04_prompt.txt'), 'w', encoding='utf-8', newline='').write(venice_text)
    return os.path.join(vroot, 'live2')


def run(cmd, cwd, env_extra, log):
    env = dict(os.environ, **env_extra)
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=900)
    open(os.path.join(LOGS, log), 'w').write(p.stdout + '\n--- stderr ---\n' + p.stderr)
    return p


def tap(out):
    p = [int(x) for x in re.findall(r'^# pass (\d+)$', out, re.M)]
    f = [int(x) for x in re.findall(r'^# fail (\d+)$', out, re.M)]
    return p, f


# the checker copy: archive912's check_doc.mjs with the two checklist counts read from the environment (defaults =
# the original 25 and 17), nothing else changed
os.makedirs(os.path.join(HERE, 'tools'), exist_ok=True)
chk = open(os.path.join(A912, 'tools', 'check_doc.mjs'), encoding='utf-8').read()
for old, new in [("assert.equal(cl.length, 25);", "assert.equal(cl.length, Number(process.env.CL_TOTAL || 25));"),
                 ("assert.equal(cl.filter(c => c.section === '18').length, 17);",
                  "assert.equal(cl.filter(c => c.section === '18').length, Number(process.env.CL_18 || 17));"),
                 ("'parseChecklist ids === CHECKLIST_REACH keys (25)'", "`parseChecklist ids === CHECKLIST_REACH keys (${cl.length})`")]:
    once(chk, old, 'check_doc copy')
    chk = chk.replace(old, new)
open(os.path.join(HERE, 'tools', 'check_doc.mjs'), 'w', encoding='utf-8').write(
    '// COPY of archive912/tools/check_doc.mjs; only change: the checklist counts come from CL_TOTAL / CL_18 (defaults 25 / 17)\n' + chk)

R = []
TREE = os.path.join(HERE, 'testtree')
BASE = os.path.join(HERE, 'testtree_base')
live2_new = build_tree(TREE, doc_out, new_sha, ven, REACH_ROWS, NEW_TRACES)
live2_base = build_tree(BASE, doc_b, DOC_SHA, v0, None, None)
R.append(f'amended doc: {len(doc_out)} bytes (pending patch {len(doc_b)}, +{len(doc_out) - len(doc_b)}), sha256 {new_sha}')
R.append(f'Venice 04: {len(ven.encode())} bytes (+{len(ven.encode()) - len(v_b)}); 04_short: {len(vs.encode())} bytes (+{len(vs.encode()) - len(vs_b)}); line map unchanged; group L {"in" if LOOK else "left out"}')
R.append('no new "brown", "socks" or "roots" in the doc, 04, 04_short; the 07 hair sentence has neither brown nor roots')

# 1. checkers
p = run(['node', os.path.join(A912, 'tools', 'check_doc.mjs'), DOC_IN, V_IN, LM_IN, os.path.join(BASE, 'js')], HERE, {}, 'check_doc_base_original.log')
R.append('check_doc (archive912 original) on the pending patch, baseline: ' + ('ALL CHECKS PASSED' if 'ALL CHECKS PASSED' in p.stdout else 'FAILED, see logs/check_doc_base_original.log'))
p = run(['node', os.path.join(HERE, 'tools', 'check_doc.mjs'), os.path.join(OUT, 'Taylor_ID.amended.txt'), os.path.join(OUT, '04_prompt.txt'),
         os.path.join(OUT, 'linemap.json'), os.path.join(TREE, 'js')], HERE, {'CL_TOTAL': '28', 'CL_18': '20'}, 'check_doc_amended.log')
R.append('check_doc (copy, counts 28/20) on the amended doc + amended 04: ' + ('ALL CHECKS PASSED' if 'ALL CHECKS PASSED' in p.stdout else 'FAILED, see logs/check_doc_amended.log'))
R += ['  ' + l for l in p.stdout.strip().split('\n')]
# 2. the new §14 thinking samples through the app's own trace check (from the amended tree's js)
tc = os.path.join(TREE + '_tc.mjs')
open(tc, 'w').write("import { checkTrace } from './testtree/js/self.js';\nconst S = " + json.dumps(NEW_TRACES) + ";\nlet bad = 0;\n"
                    "for (const t of S) { const r = checkTrace(t.raw, { input: t.input, prefill: '', quote: t.quote !== false });\n"
                    "  const flags = Object.entries(r.flags).filter(([k, v]) => Array.isArray(v) ? v.length : v).map(([k]) => k);\n"
                    "  const pass = r.final === t.raw && r.regen === null && !flags.some(f => /^(restated|banned|substrate|formatted|tidy|meta|empty)$/.test(f));\n"
                    "  if (!pass) bad++; console.log((pass ? 'PASS ' : 'FAIL ') + t.id + '  ' + (flags.join(' ') || '-')); }\nprocess.exit(bad ? 1 : 0);\n")
p = run(['node', tc], HERE, {}, 'trace_check.log')
R.append('§8.1 trace check, new §14 samples: ' + ' | '.join(p.stdout.strip().split('\n')))
# 3. the mind unit suite on both copies
for name, tree, live2 in (('baseline (pending patch as is)', BASE, live2_base), ('amended', TREE, live2_new)):
    p = run(['sh', 'tests/unit/mind/run.sh'], tree, {'TAYLOR_LIVE2': live2}, 'mind_' + os.path.basename(tree) + '.log')
    ps, fs = tap(p.stdout)
    R.append(f'mind unit suite, {name}: exit {p.returncode}; runs pass {ps} fail {fs}')
    if p.returncode:
        R += ['  ' + l for l in re.findall(r'^not ok .*$', p.stdout, re.M)[:20]]
open(os.path.join(OUT, 'RESULTS.txt'), 'w').write('\n'.join(R) + '\n')
write_md(R)
print('\n'.join(R))
