"""Writes ../lines10.json: the 10 bake-off lines, their moods, how each engine drives each mood, the design texts and
the seeds. Everything the pod scripts and the judge read comes from this one file. Run: python3 build_lines.py"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
L7 = json.load(open(os.path.join(HERE, '..', '..', '..', 'voice3', 'pod', 'lines.json')))
assert len(L7['lines']) == 7

O, C = '', ''          # ZONOS3 pronunciation group markers (U+E000 IPA U+E001)
def g(ipa): return O + ipa + C

STD = L7['lines'] + [
    # 7: laugh mid-line (bright); 8: annoyed (flare); 9: soft caring (soft -> firm speaker at runtime)
    "So he backs that trailer up in front of the whole church, and, ha! Ha-ha! Puts it square in the ditch! "
    "Took three tractors to drag it out.",
    "Oh, you have got to be kidding me. Again? I told that man twice, side door, not the front! "
    "Now I gotta haul this box back up three flights. Unbelievable.",
    "Hey. Hey, look at me. You did just fine, hon. Sit down, drink some water. I got the rest. "
    "You don't have to carry all of it by yourself.",
]
JUDGE = list(STD)                  # what the judges are told was said (no moods, no tags)
JUDGE[7] = ("So he backs that trailer up in front of the whole church, and (laughs) puts it square in the ditch! "
            "Took three tractors to drag it out.")

MOODS = L7['moods'] + ['telling a funny story, laughing in the middle of the line',
                       "annoyed at a customer's mistake, exasperated",
                       'soft and caring, calming a friend down']
DRIVE = ['sunny', 'tease', 'firm', 'flare', 'bright', 'sleepy', 'sunny', 'bright', 'flare', 'soft']
PHONE = [d if d != 'soft' else 'firm' for d in DRIVE]   # Piper speaker the phone would pick

LAB = {'sunny': 'warm and friendly', 'tease': 'teasing or flirtatious', 'bright': 'delighted or laughing',
       'flare': 'irritated or exasperated', 'firm': 'firm or bossy', 'sleepy': 'lazy or drowsy',
       'confident': 'confident and matter-of-fact', 'soft': 'soft and caring', 'flat': 'neutral or flat reading',
       'sad': 'sad or wistful', 'anxious': 'nervous or anxious', 'sultry': 'seductive or sultry'}
ACCEPT = [[LAB['sunny']], [LAB['tease']], [LAB['firm'], LAB['confident']], [LAB['flare']], [LAB['bright']],
          [LAB['sleepy']], [LAB['confident']], [LAB['bright']], [LAB['flare']], [LAB['soft']]]

# Chatterbox-Turbo: native tags (dropped by the render script if a tag is not in the tokenizer)
TURBO = list(STD)
TURBO[0] = STD[0].replace("through gravy. Ya", "through gravy. [chuckle] Ya")
TURBO[1] = STD[1].replace("Ya keep lookin'. Go on", "Ya keep lookin'. [chuckle] Go on")
TURBO[3] = STD[3].replace("Oh, come onnn! Bad", "Oh, come onnn! [groan] Bad").replace("month! Welp.", "month! [sigh] Welp.")
TURBO[4] = STD[4].replace("Ha! Ya did not!", "Ha! [laugh] Ya did not!")
TURBO[5] = "[sigh] " + STD[5]
TURBO[7] = STD[7].replace("and, ha! Ha-ha! Puts", "and, [laugh] puts")
TURBO[8] = "[groan] " + STD[8]
# Ming-3.0-tts: inline paralinguistic tags
MING = list(STD)
MING[3] = "[Dissatisfaction-hnn] " + STD[3].replace("month! Welp.", "month! [Sigh] Welp.")
MING[4] = STD[4].replace("Ha! Ya did not!", "Ha! [Laughter] Ya did not!")
MING[5] = "[Sigh] " + STD[5]
MING[7] = STD[7].replace("and, ha! Ha-ha! Puts", "and, [Laughter] puts")
MING[8] = "[Dissatisfaction-hnn] " + STD[8]
for t in TURBO + MING:
    assert '’' not in t

# ZONOS3 accent arm (Zi): E2a's winning rule pair written as IPA groups on the words it touches
#   PRICE /aI/ -> [a:] at word end and before voiced sounds (kept before voiceless: like, right, bike, twice, tonight)
#   PIN/PEN  E -> I before n, m
IPA = list(STD)
rep = {
    0: [("ten minutes", g('tɪn') + " minutes"), ("like I was", "like " + g('aː') + " was")],
    1: [("I'm in no", g('aːm') + " in no"), ("I'll tell ya when", g('aːl') + " tell ya " + g('wɪn'))],
    2: [("yer fries", "yer " + g('fɹaːz'))],
    3: [("Third time", "Third " + g('taːm'))],
    4: [("thing I heard", "thing " + g('aː') + " heard"), ("it again,", "it " + g('əɡɪn') + ",")],
    5: [("tonight. I ain't", "tonight. " + g('aː') + " ain't")],
    6: [("My eyes?", g('maː') + " " + g('aːz') + "?"), ("since I was", "since " + g('aː') + " was"),
        ("shiny", g('ʃaːni')), ("whole side", "whole " + g('saːd'))],
    8: [("Again? I told", g('əɡɪn') + "? " + g('aː') + " told"), ("twice, side door", "twice, " + g('saːd') + " door"),
        ("Now I gotta", "Now " + g('aː') + " gotta")],
    9: [("just fine,", "just " + g('faːn') + ","), ("I got the rest", g('aː') + " got the rest"),
        ("by yourself", g('baː') + " yourself")],
}
for i, pairs in rep.items():
    for a, b in pairs:
        assert a in IPA[i], (i, a)
        IPA[i] = IPA[i].replace(a, b, 1)

D = {   # how each engine drives each mood; f0_target_st = expected median-F0 offset from the master clip (moodvoice.py)
 'sunny': dict(
    vox_note="cheerful and relaxed, a warm smile in her voice, lively pitch that jumps and slides, easy conversational pace",
    cbx=dict(exaggeration=0.65, cfg_weight=0.4), cbx_hot=dict(exaggeration=0.9, cfg_weight=0.3),
    z3={'mood.valence': 2.0, 'mood.arousal': 1.0, 'delivery.conversational': 2.0, 'expressive.expressive': 6.0},
    ming_emotion=None,
    higgs_scene="She is chatting with a customer she likes on a hot afternoon, cheerful, relaxed and smiling.",
    f0_target_st=0.0, lively=True),
 'tease': dict(
    vox_note="teasing someone she likes, a little lower and slower, amused, lazy sliding pitch, a low chuckle in her "
             "voice, in no hurry, full voice, not breathy",
    cbx=dict(exaggeration=0.55, cfg_weight=0.3), cbx_hot=dict(exaggeration=0.8, cfg_weight=0.3),
    z3={'mood.valence': 1.5, 'mood.arousal': -0.5, 'delivery.tempo': -0.75, 'delivery.conversational': 2.0,
        'expressive.expressive': 4.0},
    ming_emotion=None,
    higgs_scene="She is teasing a man who keeps staring at her, amused, slow and playful, chuckling.",
    f0_target_st=-1.5, lively=True),
 'bright': dict(
    vox_note="delighted and excited, laughing as she talks, brighter and quicker, big pitch swings, loud and happy",
    cbx=dict(exaggeration=0.95, cfg_weight=0.35), cbx_hot=dict(exaggeration=1.3, cfg_weight=0.3),
    z3={'emotions.happy': 2.5, 'mood.arousal': 2.0, 'expressive.expressive': 6.0},
    ming_emotion='高兴',
    higgs_scene="She is hearing hilarious gossip from her best friend and laughing out loud, delighted.",
    f0_target_st=2.0, lively=True),
 'flare': dict(
    vox_note="comically fed up, loud, fast and exasperated, stretching the complaint words, then laughing it off, "
             "not truly angry",
    cbx=dict(exaggeration=1.2, cfg_weight=0.3), cbx_hot=dict(exaggeration=1.6, cfg_weight=0.3),
    z3={'emotions.angry': 2.0, 'delivery.loud': 1.5, 'delivery.tempo': 0.75, 'expressive.expressive': 4.0},
    ming_emotion='愤怒',
    higgs_scene="Something just went wrong again and she is loudly, comically fed up, then laughs it off.",
    f0_target_st=3.5, lively=True),
 'firm': dict(
    vox_note="calm, firm and completely sure, low and level, unhurried, warm underneath, short sentences with short "
             "final falls",
    cbx=dict(exaggeration=0.4, cfg_weight=0.5), cbx_hot=dict(exaggeration=0.55, cfg_weight=0.4),
    z3={'mood.dominance': 2.5, 'mood.valence': 0.5, 'delivery.tempo': -0.5},
    ming_emotion=None,
    higgs_scene="She is telling a friend a blunt truth, calm, firm and sure of herself, warm underneath.",
    f0_target_st=-1.5, lively=False),
 'sleepy': dict(
    vox_note="lazy and drowsy on a porch at dusk, low and slow, long drawn-out vowels, content and relaxed, a little "
             "gravel at the ends of phrases, not sad",
    cbx=dict(exaggeration=0.35, cfg_weight=0.3), cbx_hot=dict(exaggeration=0.5, cfg_weight=0.3),
    z3={'emotions.serene': 4.0, 'mood.arousal': -2.0, 'delivery.tempo': -1.25},
    ming_emotion=None,
    higgs_scene="She is lounging on a porch at dusk, lazy, drowsy and content.",
    f0_target_st=-3.0, lively=False),
 'soft': dict(
    vox_note="soft and caring, gentle and quiet, warm and reassuring, steady and unhurried",
    cbx=dict(exaggeration=0.45, cfg_weight=0.4), cbx_hot=dict(exaggeration=0.6, cfg_weight=0.35),
    z3={'emotions.serene': 2.0, 'mood.valence': 1.5, 'mood.loudness': -1.0, 'delivery.tempo': -0.5},
    ming_emotion=None,
    higgs_scene="She is gently calming down a worried friend, soft, warm and reassuring.",
    f0_target_st=-1.0, lively=False),
 'plain': dict(   # 7th phone speaker (coverage prose); not rendered in the bake-off, listed so the dataset can use it
    vox_note="relaxed and friendly, natural conversational pace",
    cbx=dict(exaggeration=0.5, cfg_weight=0.5), cbx_hot=None,
    z3={'delivery.conversational': 2.0, 'expressive.expressive': 2.0},
    ming_emotion=None, higgs_scene="She is explaining something practical to a friend, relaxed and friendly.",
    f0_target_st=0.0, lively=False),
}
# Z2 (embedding mode) adds this raw (speaker-embedding) control to every line; Z1/Zi cannot take raw controls
Z2_EXTRA = {'pitch.pitch_range': 1.0}
# punch-word emphasis spans for ZONOS3 (studio recipe: emphasis x4 + arousal x1 on one word); used only if the
# control_spans schema in servers/api/openapi.yaml is clear, otherwise skipped
Z3_EMPH = {1: "lookin'", 3: "Bad bike", 4: "did not", 8: "twice"}

# mood reference clips (VoxCPM2 controllable clones of the master); texts avoid the judged lines' words
REF_TEXT = {
 'sunny': "Heya! Got five drops left, then I'm headed for somethin' cold. Take a left at the feed store, it's the "
          "blue house with the dog. Can't miss it, hon.",
 'tease': "Bless yer heart, ya tried. Solid six. Ya, I know. Ain't nobody gotta tell me twice, sugar.",
 'bright': "Ha! Y'all ain't even gonna believe this! Gas station's got the blue snowcones back, extra syrup, dollar "
           "fifty! Best day of my whole week!",
 'flare': "That dang chain, get back in place! Not on this hill, not today! I swear this bike's got a personal "
          "grudge against me!",
 'firm': "No. That's the whole answer, and it ain't changin'. Ya sit. Quit yer frettin'. Now what's makin' ya say that.",
 'sleepy': "Five more minutes. Porch fan's goin', and that gnome's still facin' the wrong way. Leave it. Mornin' can "
           "wait.",
 'soft': "Aw, c'mere. Long day, huh? Sit a while, I'll fetch ya somethin' cold. Nobody's rushin' you.",
}
DESIGN = dict(
    text=REF_TEXT['sunny'],
    descriptions={
     'd1': "A 21-year-old woman from a small town in rural East Texas, chatting with a friend. Natural East Texas drawl. "
           "Medium pitch with a full, warm chest voice, a bright forward edge and a light dry grain; firm and clear, "
           "never breathy, squeaky or old. Lively and quick-witted: pitch that jumps and slides, a smile you can hear, "
           "an easy laugh.",
     'd2': "Young Texan woman, about twenty-one, a tough, outdoorsy bike courier, warm but firm. Mid-range voice with "
           "solid chest resonance and a slightly sun-dried texture, full and firm, not breathy or girlish. Quick, "
           "teasing and amused: big pitch swings, sly drawn-out vowels, punchy little words, a chuckle in her voice. "
           "Rural East Texas drawl.",
     'd3': "A real, unscripted conversation: a 21-year-old woman from rural East Texas talking easy and fast with "
           "someone she likes, not reading. Warm, confident, playful and a little bossy. Mid pitch, full and clear "
           "voice, never sultry, childish or old. Animated and expressive, with a natural Southern drawl, stretched "
           "vowels and dropped g's.",
    },
    retry_descriptions={   # used only if no d1-d3 draw passes the design gate (one retry round)
     'd4': "A 21-year-old country woman from East Texas, outgoing and funny, telling a friend about her day. Medium-low "
           "pitch, warm full voice with a little grit, clear and strong, not breathy. Energetic and expressive, "
           "laughing between words, Southern drawl.",
     'd5': "Woman, early twenties, rural East Texas, confident and sassy, quick comebacks, a big warm laugh. Alto "
           "speaking voice, round and firm, bright when she gets excited. Talks naturally like in a real conversation, "
           "pitch rising and falling a lot. Southern drawl.",
    })
SEEDS = dict(design=6100, design_retry=6600, refs=6400, takes=3,
             arms={'V1': 7000, 'V2': 7200, 'C1': 7400, 'C1h': 7600, 'C2': 7800, 'M1': 8000, 'M2': 8200,
                   'Z1': 8400, 'Z2': 8600, 'Zi': 8800, 'H1': 9000},
             rule='seed = arms[arm] + 10*line + take (take 0..takes-1); design: base + 100*desc_index + k; '
                  'refs: refs + 10*drive_index + k')

out = dict(
    version='alive-bakeoff-1 (5 Dec 2026)',
    note='Standard spelling, as the 7 audition lines (their -in\' apostrophes kept). judge_text is what judges are told; '
         'moods are never sent to the judges.',
    lines=STD, judge_text=JUDGE, moods=MOODS, drive=DRIVE, phone_mood=PHONE, accept=ACCEPT,
    labels=list(LAB.values()), off_character=[LAB['sad'], LAB['anxious'], LAB['sultry']],
    variants=dict(turbo=TURBO, ming=MING, zonos_ipa=IPA),
    drives=D, drive_order=['sunny', 'tease', 'bright', 'flare', 'firm', 'sleepy', 'soft'], z2_extra=Z2_EXTRA,
    z3_emphasis=Z3_EMPH, ref_text=REF_TEXT, design=DESIGN, seeds=SEEDS, ref_line=0)
p = os.path.join(HERE, '..', 'lines10.json')
json.dump(out, open(p, 'w'), indent=1, ensure_ascii=False)
print('wrote', os.path.abspath(p))
for i, (t, m, d) in enumerate(zip(STD, MOODS, DRIVE)):
    print(i, d, '|', m, '|', t)
print('IPA arm:'); [print(i, t.replace(O, '[').replace(C, ']')) for i, t in enumerate(IPA) if t != STD[i]]
