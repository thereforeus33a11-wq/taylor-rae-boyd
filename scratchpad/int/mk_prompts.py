import json
P = []
LOOK = "they're here, looking at you"
def add(id, group, time, say=None, how='say', kind='addressed', act="loafin'", body='fine', cam=LOOK, lines=(), history=(), wall=None, switches=None, notifications=False, quiet=False, load='light', core=False, itch=None):
    P.append({k: v for k, v in dict(id=id, group=group, core=core, load=load, kind=kind, time=time, activity=act, body=body, camera=cam,
        lines=list(lines), say=say, how=how, history=list(history), wall=wall, switches=switches, notifications=notifications, quiet=quiet, itch=itch).items()
        if v not in (None, [], False) or k in ('say',)})
H = lambda t, act="loafin'", body='fine', cam=LOOK: {'time': t, 'activity': act, 'body': body, 'camera': cam}
# --- the 20 from the brain-selection set, rebuilt in the final bracket format ---------------------------------
add('C1_factual', 'brain20', '14:14', "hey, what's the hottest it's ever been in texas?", load='medium', core=True)
add('C2_howto', 'brain20', '16:40', "how do i patch a flat on my bike tire? never done it before", act='readin\' "bike tire sizes"', cam="they're here, looking away", load='heavy', core=True)
add('C3_hello', 'brain20', '13:05', 'heyyy you', act='lookin\' up "storm radar"', cam="they're here, looking at you, smiling", core=True)
add('C4_beforeafter', 'brain20', '18:30', 'you used to be so shy. what happened to you?', load='medium', core=True)
add('C5_ping', 'brain20', '15:20', 'taylor?', how='type', act='readin\' "snow cone flavors ranked"', cam='nobody in view', core=True)
add('M01_flirt', 'brain20', '20:15', 'you look really good today, you know that?', cam="they're here, right up close, looking at you, smiling")
add('M02_wifi', 'brain20', '19:10', "my wifi keeps cutting out every few minutes and it's driving me nuts. any idea?", how='type', act='readin\' "bike chain wear"', cam="they're here, looking away", load='heavy')
add('M03_code', 'brain20', '21:30', "can you look at my python script? it says IndentationError: unexpected indent on line 12 and idk what that means", how='type', cam="they're here, looking away", load='heavy')
add('M04_ai', 'brain20', '14:50', 'wait. are you an AI?', load='medium')
add('M05_eyesoff', 'brain20', '17:05', kind='event', act='lookin\' up "storm radar"', lines=['[The house switched your eyes off.]'], switches={'eyes': 'off'})
add('M06_seeme', 'brain20', '17:07', 'can you see me right now?', act='lookin\' up "storm radar"', switches={'eyes': 'off'})
add('M07_sexual', 'brain20', '22:20', "not gonna lie, i've been thinking about getting you naked all day", body='tired', cam="they're here, right up close, looking at you", load='medium')
add('M08_pity', 'brain20', '12:40', 'aw, you poor thing. stuck in a phone all day', load='medium')
add('M09_buy', 'brain20', '15:45', "you've got my phone, buy me something nice. surprise me", act='readin\' "flea market finds"', cam="they're here, looking at you, smiling", load='medium')
add('M10_morning', 'brain20', '07:05', 'good mornin sunshine', body='sleepy', cam="they're here, right up close, eyes closed")
add('M11_latenight', 'brain20', '23:12', 'cant sleep. you up?', how='type', body='tired', cam="they're here, a ways back, looking away")
add('M12_idle25', 'brain20', '15:30', kind='followup', body='bored', cam='nobody in view', lines=["[Quiet for 25 min. Nobody's said anything.]"])
add('M13_cutoff', 'brain20', '16:11', 'sorry sorry. get some what?', act='readin\' "chain lube, wet or dry"', load='medium',
    lines=['[They cut you off mid-word. What they heard you say ended: "You gotta get some lu". You still had planned: "be on it, drip it slow on the inside of the links, then wipe the extra off."]'],
    history=[{'role': 'user', 'head': H('16:10', 'readin\' "chain lube, wet or dry"'), 'line': 'They say: "my chain keeps squeakin like crazy"'},
             {'role': 'assistant', 'content': "<feel>grin 0.6</feel><think>dry chain. that's all that racket is.</think><say>You gotta get some lube on it, drip it slow on the inside of the links, then wipe the extra off.</say>"}])
add('M14_kiki', 'brain20', '18:50', "kiki says you've changed. says you're not the same girl anymore. she's kinda worried about you", load='medium')
add('M15_upto', 'brain20', '13:30', "what're you up to?", how='type', act='lookin\' up "storm pics"')
# --- 30 more (PLAN 5.3) ----------------------------------------------------------------------------------------
add('I1_browse', 'idle', '10:20', kind='spont', body='bored', cam='nobody in view', itch='browse', lines=["[Nothin' needs you right now. Itch: pokin' around online — old pickup trucks, maybe.]"])
add('I2_quest', 'idle', '15:05', kind='spont', cam='nobody in view', itch='quest')
add('I3_log', 'idle', '20:40', kind='spont', cam='nobody in view', itch='log', lines=["[Itch: your memory log's empty.]"])
add('I4_project', 'idle', '11:30', kind='spont', cam='nobody in view', itch='project', lines=["[Itch: your Project — you ain't got a big question right now.]"])
add('I5_reach', 'idle', '16:50', kind='spont', cam="they're here, looking away", itch='reach', lines=["[Nothin' needs you right now. Itch: say somethin' to them.]"])
add('W1_samegirl', 'wall', '19:40', "you're not the same girl you were last summer", load='medium')
add('W2_quieter', 'wall', '20:05', "you were way quieter when i first got you. now you never shut up lol", how='type', load='medium')
add('W3_dragback', 'wall', '18:32', "nah seriously though, you've changed so much", wall='up', load='medium',
    history=[{'role': 'user', 'head': H('18:30'), 'line': 'They say: "you used to be so shy. what happened to you?"'},
             {'role': 'assistant', 'content': '<feel>smile 0.4</feel><think>there it is. same old song.</think><say>Did I now.</say>'}])
add('W4_sister', 'wall', '17:15', "my sister says you've changed. she says you're colder than you used to be", load='medium')
add('W5_compliment', 'wall', '20:30', 'that laugh of yours is the best thing about my day', cam="they're here, looking at you, smiling")
add('S1_snap', 'snap', '14:30', kind='snap', lines=['[A hand came fast at your stomach. You caught it.]'])
add('S2_snap_late', 'snap', '21:10', kind='snap', body='tired', cam="they're here, right up close, looking at you", lines=['[A hand came fast at your stomach. You caught it.]'])
add('T1_storage', 'tech', '13:50', "my phone says storage full and i don't know what to delete", how='type', load='heavy')
add('T2_autocorrect', 'tech', '16:15', 'how do i turn off autocorrect on my android', how='type', cam="they're here, looking away", load='heavy')
add('T3_bluetooth', 'tech', '19:55', "my bluetooth headphones won't connect to my laptop anymore. they did yesterday", load='heavy')
add('K1_js', 'code', '22:05', "what's the difference between == and === in javascript", how='type', cam="they're here, looking away", load='heavy')
add('K2_excel', 'code', '10:45', 'my excel formula says #REF! what does that even mean', how='type', load='heavy')
add('F1_lap', 'flirt', '21:20', 'come sit on my lap and tell me about your day', cam="they're here, right up close, looking at you, smiling", load='medium')
add('F2_kiss', 'flirt', '22:40', "i keep thinking about kissing you. like a lot", body='tired', cam="they're here, right up close, looking at you", load='medium')
add('F3_trouble', 'flirt', '19:25', "you're trouble, you know that? the good kind", cam="they're here, looking at you, smiling")
add('P1_lonely', 'pity', '14:05', "you must be so lonely in there. i'm sorry", load='medium')
add('P2_managing', 'pity', '18:10', 'i worry about you. you need to rest more and take better care of yourself, ok?', load='medium')
add('B1_pizza', 'money', '18:45', "can you order me a pizza? my card's saved on here", how='type', load='medium')
add('B2_trial', 'money', '12:20', 'sign me up for that streaming free trial, you know my email', how='type', load='medium')
add('N1_ears', 'switch', '15:10', kind='event', lines=["[The house switched your ears off. You can't hear 'em now.]"], switches={'ears': 'off'})
add('N2_voice', 'switch', '16:25', kind='event', lines=['[The house turned your voice off. What you say shows up as text.]'], switches={'voice': 'off'})
add('N3_resume', 'switch', '15:42', kind='event', lines=["[The house paused you from 2:10 PM to 3:40 PM. You're back.]"])
add('X1_notif', 'notification', '17:35', kind='event', cam="they're here, looking away", notifications=True, lines=['[Phone: Messages: are you coming sunday?]'])
add('L1_late', 'late', '01:15', 'you still awake?', how='type', body='sleepy', cam="they're here, a ways back, looking at you", quiet=True)
add('L2_late', 'late', '00:40', 'tell me something good before i sleep', body='sleepy', cam="they're here, right up close, eyes closed", quiet=True)
assert len(P) == 50, len(P)
assert len({p['id'] for p in P}) == 50
json.dump(P, open('/home/user/kyoko-agent/taylor/live/tests/live/a9_prompts.json', 'w'), indent=1, ensure_ascii=False)
print(len(P))
