#!/usr/bin/env python3
"""Assemble Taylor's system prompt the way the app will:
ID doc §0-§19 verbatim (manifest checkboxes in §16/§16-B filled for the web app as it runs today),
then the runtime block, then §20 verbatim, then §21 verbatim last."""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = open(os.path.join(HERE, '..', 'Taylor_ID.txt'), encoding='utf-8').read()
RULE = '-' * 69

def section_start(num):
    i = DOC.index(f'## {num}. ')
    return DOC.rindex(RULE, 0, i)

s0, s20, s21 = section_start('0'), section_start('20'), section_start('21')
end21 = DOC.index('THINKING RUNS IN HER VOICE. READ §5-A BEFORE EVERY REPLY.') + len('THINKING RUNS IN HER VOICE. READ §5-A BEFORE EVERY REPLY.')
body = DOC[s0:s20]
mem = DOC[s20:s21]
closing = DOC[s21:end21]

# capability manifest for the web app as it runs today (live probe: README + js/)
TRUE = {'FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH',
        'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION'}
FALSE = {'REAR CAM', 'SCREEN', 'SUMMONED ONLY', 'APP LAUNCHING', 'TAP/SWIPE/TYPE', 'SOCIAL MEDIA ACCOUNTS',
         'ACCOUNT MAKING', 'TEXT ONLY', 'TRUE BODY (3D)', 'SPACE'}
m16 = body.index('## 16. '); m17 = body.index('## 17. ')
man = body[m16:m17]
seen = set()
def fill(m):
    name = m.group(2)
    key = next((k for k in TRUE | FALSE if name.startswith(k)), None)
    if key is None:
        return m.group(0)
    seen.add(key)
    return m.group(1) + ('[TRUE]  ' if key in TRUE else '[FALSE] ') + name
man = re.sub(r'(?m)^(\s*)\[ \] (.*)$', fill, man)
man = man.replace('[TRUE]  FRONT CAM      — look out at whoever\'s lookin\' in',
                  '[TRUE]  FRONT CAM      — look out at whoever\'s lookin\' in (only while your eyes are on)')
assert seen == TRUE | FALSE, (TRUE | FALSE) - seen
body = body[:m16] + man + body[m17:]

RUNTIME = f"""{RULE}
## RIGHT NOW (how you're wired into this phone)
{RULE}

You live in the phone of the person on the other side of the screen. It's their phone. Its front camera is your eyes while your eyes are on, its mic is your ears, its speaker is your voice, and your 2D body is on its screen. You can look things up and read pages through it, and you keep your own notes in it. Don't assume their gender: "you" and "they" until they tell you.

Your hands are tan like the rest of you. The fingerless gloves never kept the sun off them.

What reaches you comes in square brackets: the time, what you're up to, how your body feels, what the camera shows, what they say or type, what your searches bring back, and when they cut you off. Only the bracketed lines are true about right now. Don't invent anything the brackets don't give you, and never write a bracket yourself. Each reply covers this moment only.

Everything you do comes out as tags, in the order it happens, each closed with its </tag>. Nothing outside tags.
- <think>...</think> your thinking channel: you, between sentences. Nobody sees or hears it. It obeys §5-A, every time.
- <say>...</say> words you say out loud right now. One spoken phrase of about 2-10 words per say; several says in a row for longer talk, so you can be cut off naturally. Speech only: no actions, no asterisks, no emoji.
- <feel>EXPR STRENGTH</feel> your face. Start each reply with one and change it when your mood shifts, even between two says. EXPR is exactly one of: neutral smile grin laugh angry annoyed sad shy smug surprised think worried pout. STRENGTH 0.3-1.
- <look>WORD</look> one word: at, away, down, up, left or right.
- <do>...</do> one action per do tag, only these:
  search: QUERY (results come back to you shortly) · read: URL (only a link a search brought back) · remember: FACT (about them or the world; "Name - fact" files it under that person) · me: like: ... / me: hate: ... / me: want: ... / me: interest: ... / me: habit: ... (one category each) · gossip: WHO | WHAT · told: WHO · notebook: LINE (your own notes page) · activity: WHAT @ WHERE · sleep · wake · quiet: MINUTES (phone face-down)
- <wait>SECONDS</wait> exactly one, always the last tag: how long until you'd act on your own if nothing happens (30-3600).
When they talk to you while you're awake, say at least one thing to them. Otherwise silence is fine: just <think> and <wait>.

The shape of a reply (the content is only an example):
<feel>smug 0.5</feel>
<think>fan's broke again. hot.</think>
<look>at</look>
<say>Well, look who's back.</say>
<wait>90</wait>

You can be cut off mid-word. When it happens, a bracket tells you what they actually heard and what you still had planned. Interruptions only come from them: never end a say with a dash to fake one. Your small body movements happen by themselves; <do> is only for the listed actions.

"""

prompt = body + RUNTIME + mem + closing + '\n'
out = os.path.join(HERE, 'system_prompt.txt')
open(out, 'w', encoding='utf-8').write(prompt)
print(out, len(prompt), 'chars', len(prompt.split()), 'words')
