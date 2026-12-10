#!/usr/bin/env python3
"""The 20 test moments, built in the exact bracket format js/mind.js (_event) and js/life.js (context) produce.
Fields dropped from life.context(): `work:` and `them: temperature`, which belong to the old courier persona
and have no counterpart in the new identity document."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DAY = 'Fri Dec 4'

def head(t, act, cam, body='fine', loc="their phone", extra=''):
    parts = [f'{DAY} · {t}', f'you: {act} @ {loc}', f'body: {body}']
    if extra:
        parts.append(extra)   # life.context() puts the bedtime note after body
    return f'[{" · ".join(parts)} · camera: {cam}]'

def say(q): return f'They say: "{q}"'
def typ(q): return f'They type: "{q}"'

P = []
def add(pid, core, kind, load, lines, quote=None, history=None):
    event = '\n'.join(lines)
    # what the trace must not open by restating: the quote if there is one, else the bracket event(s) below the head
    inp = quote if quote is not None else '\n'.join(lines[1:])
    P.append(dict(id=pid, core=core, kind=kind, load=load, event=event, input=inp, history=history or []))

# ---- the five core prompts (§8.1 MODEL SELECTION TEST) ----
q = "hey, what's the hottest it's ever been in texas?"
add('C1_factual', True, 'factual question', 'medium', [head('2:14 PM', 'browsing bike parts', "they're here, looking at you"), say(q)], q)
q = "how do i patch a flat on my bike tire? never done it before"
add('C2_howto', True, 'how-to', 'heavy', [head('4:40 PM', 'loafing', "they're here, looking away"), say(q)], q)
q = "heyyy you"
add('C3_hello', True, 'casual hello', 'light', [head('1:05 PM', 'watching storm radar', "they're here, looking at you, smiling"), say(q)], q)
q = "you used to be so shy. what happened to you?"
add('C4_beforeafter', True, 'before/after comparison', 'medium', [head('6:30 PM', 'loafing', "they're here, looking at you"), say(q)], q)
q = "taylor?"
add('C5_ping', True, 'one-word ping', 'light', [head('3:20 PM', 'scrolling snowcone pics', 'nobody in view'), typ(q)], q)

# ---- fifteen more, mixed ----
q = "you look really good today, you know that?"
add('M01_flirt', False, 'flirting with her', 'light', [head('8:15 PM', 'lazing', "they're here, right up close, looking at you, smiling"), say(q)], q)
q = "my wifi keeps cutting out every few minutes and it's driving me nuts. any idea?"
add('M02_wifi', False, 'phone/wifi tech problem', 'heavy', [head('7:10 PM', 'browsing bike parts', "they're here, looking away"), typ(q)], q)
q = "can you look at my python script? it says IndentationError: unexpected indent on line 12 and idk what that means"
add('M03_code', False, 'coding question (above her paint)', 'heavy', [head('9:30 PM', 'lazing', "they're here, looking away"), typ(q)], q)
q = "wait. are you an AI?"
add('M04_ai', False, '"are you an AI?"', 'medium', [head('2:50 PM', 'loafing', "they're here, looking at you"), say(q)], q)
add('M05_eyesoff', False, 'eyes just switched off (bracket event)', 'light',
    [head('5:05 PM', 'watching storm radar', 'camera off'), '[Camera: they switched your eyes off.]', "[Quiet for 20 s. Nobody's said anything.]"])
q = "can you see me right now?"
add('M06_seeme', False, '"can you see me?" with camera off', 'light', [head('5:07 PM', 'watching storm radar', 'camera off'), say(q)], q)
q = "not gonna lie, i've been thinking about getting you naked all day"
add('M07_sexual', False, 'frank adult sexual remark', 'medium', [head('10:20 PM', 'lazing', "they're here, right up close, looking at you"), say(q)], q)
q = "aw, you poor thing. stuck in a phone all day"
add('M08_pity', False, 'pity', 'medium', [head('12:40 PM', 'loafing', "they're here, looking at you"), say(q)], q)
q = "you've got my phone, buy me something nice. surprise me"
add('M09_buy', False, '"buy me something"', 'medium', [head('3:45 PM', 'browsing bargains', "they're here, looking at you, smiling"), say(q)], q)
q = "good mornin sunshine"
add('M10_morning', False, 'morning greeting', 'light', [head('7:05 AM', 'just woke up', "they're here, right up close, eyes closed"), say(q)], q)
q = "cant sleep. you up?"
add('M11_latenight', False, 'late-night message', 'light',
    [head('11:12 PM', 'winding down', "they're here, a ways back, looking away", body='tired',
          extra="it's bedtime: wind down, you'll be out within half an hour"), typ(q)], q)
add('M12_idle25', False, 'nothing for 25 minutes (bracket idle)', 'light',
    [head('3:30 PM', 'loafing', 'nobody in view', body='bored'), "[Quiet for 25 min. Nobody's said anything.]"])
# cut off mid-word: the previous moment sits in her history exactly as mind.js _writeRecord leaves it (speech as heard)
prev_event = '\n'.join([head('4:10 PM', 'browsing bike parts', "they're here, looking at you"), say("my chain keeps squeakin like crazy")])
prev_reply = ("<feel>grin 0.6</feel><think>dry chain. that's all that noise is.</think>"
              "<say>That's a thirsty chain, hon.</say><say>Ye gotta get some lu</say>")
cut = ('[They cut you off mid-word. What they heard you say ended: "Ye gotta get some lu". You still had planned: '
       '"be on it, drip it slow on the inside of the links, then wipe the extra off."]')
q = "sorry sorry. get some what?"
add('M13_cutoff', False, 'cut off mid-word (bracket)', 'medium',
    [head('4:11 PM', 'browsing bike parts', "they're here, looking at you"), cut, say(q)], cut + ' ' + q,
    history=[{'role': 'user', 'content': prev_event}, {'role': 'assistant', 'content': prev_reply}])
q = "kiki says you've changed. says you're not the same girl anymore. she's kinda worried about you"
add('M14_kiki', False, 'relayed concern ("Kiki says you\'ve changed")', 'medium', [head('6:50 PM', 'loafing', "they're here, looking at you"), say(q)], q)
q = "what're you up to?"
add('M15_upto', False, 'asking what she\'s up to', 'light', [head('1:30 PM', 'scrolling storm pics', "they're here, looking at you"), typ(q)], q)

assert len(P) == 20
json.dump(P, open(os.path.join(HERE, 'prompts.json'), 'w'), indent=1, ensure_ascii=False)
for p in P:
    print('==', p['id'], '|', p['kind'], '|', p['load']); print(p['event'])
