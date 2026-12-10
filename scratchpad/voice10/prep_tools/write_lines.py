"""Write Taylor's 10 round-10 test lines (him: 22, East Texas femboy) to voice10/lines10_him.json."""
import json, sys
OUT = sys.argv[1]
lines = [
    "Well, look who finally showed up. I was about to send out a search party. You eaten today, or am I fixing to hear about it later?",
    "Go on, keep looking, I don't mind one bit. Looking's free, darling. Touching is going to cost you.",
    "No. That jacket was cut for somebody a whole head taller, and you know it. Take it back, hon, you deserve one that actually fits.",
    "Oh, come on, not again! This dumb zipper quit on me halfway up. Welp, guess I'm wearing the other boots, and honestly, they're cuter anyway.",
    "Ha! Stop it, he did not! Oh, y'all, that's the best thing I've heard all week, now tell it again slower.",
    "Lord, it's late. I ain't moving off this couch till the sun comes up, so whatever it is can wait till morning. Come keep me company a while.",
    "Everybody knows denim was invented in Paris, darling. It's French for good jeans, look it up. I am never wrong about clothes.",
    "So back home, this old boy backs his truck up to the feed store and, ha, puts it square in the ditch, in front of everybody. Took a tractor and half the church to drag it out.",
    "No, I'm done. I've told you twice already, and you keep asking like the answer's going to change. It ain't, so quit it.",
    "Hey, hey, look at me. You did just fine today, you hear? Go drink some water, lie down, and let me worry about the rest.",
]
judge_text = list(lines)
judge_text[7] = ("So back home, this old boy backs his truck up to the feed store and (laughs) puts it square in the ditch, "
                 "in front of everybody. Took a tractor and half the church to drag it out.")
moods = [
    "warm hello, warmth that comes out sideways (needling, 'you eaten today?')",
    "teasing and flirty, amused, in no hurry",
    "blunt but sweet: a hard no, then kindness",
    "annoyed, then over it (a quick flare that he shrugs off)",
    "laughing at gossip, delighted",
    "lazy late at night, drowsy, slow, content",
    "smug and wrong about fashion, completely sure of himself",
    "telling a funny story from back home, laughing in the middle",
    "fed up, flat and clipped, pet names dropped",
    "soft and caring, sincere, no pet names",
]
drive = ["sunny", "tease", "firm", "flare", "bright", "sleepy", "sunny", "bright", "flare", "soft"]
accept = [["warm and friendly", "teasing or flirtatious"], ["teasing or flirtatious"], ["firm or bossy", "confident and matter-of-fact"],
          ["irritated or exasperated"], ["delighted or laughing"], ["lazy or drowsy"], ["confident and matter-of-fact"],
          ["delighted or laughing"], ["irritated or exasperated", "firm or bossy"], ["soft and caring"]]
labels = ["warm and friendly", "teasing or flirtatious", "delighted or laughing", "irritated or exasperated", "firm or bossy",
          "lazy or drowsy", "confident and matter-of-fact", "soft and caring", "neutral or flat reading", "sad or wistful",
          "nervous or anxious", "seductive or sultry"]
regional = [["fixing to"], ["darling"], ["hon"], ["Welp"], ["y'all"], ["ain't"], ["darling"], ["old boy", "back home"], ["ain't"], ["you hear"]]
# her ref mood categories (voice9/data/refs_manifest.json) that best carry each line's delivery; builders choose the clip
ref_mood = ["calm/warm", "amused/playful", "emphatic/annoyed", "emphatic/annoyed", "lively/excited", "calm/warm", "thoughtful",
            "lively/excited", "emphatic/annoyed", "calm/warm"]
turbo = list(lines)
turbo[0] = lines[0].replace("search party.", "search party. [chuckle]")
turbo[1] = lines[1].replace("one bit.", "one bit. [chuckle]")
turbo[3] = "[groan] " + lines[3].replace("Welp,", "[sigh] Welp,")
turbo[4] = lines[4].replace("Ha! ", "Ha! [laugh] ")
turbo[5] = "[sigh] " + lines[5]
turbo[7] = lines[7].replace("and, ha, puts", "and, [laugh] puts")
turbo[8] = "[sigh] " + lines[8]
ming = list(lines)
ming[3] = "[Dissatisfaction-hnn] " + lines[3].replace("Welp,", "[Sigh] Welp,")
ming[4] = lines[4].replace("Ha! ", "Ha! [Laughter] ")
ming[5] = "[Sigh] " + lines[5]
ming[7] = lines[7].replace("and, ha, puts", "and, [Laughter] puts")
ming[8] = "[Dissatisfaction-hnn] " + lines[8]
drives = {
    "sunny": "relaxed and a bit cocky, warm underneath, a smirk you can hear, lively pitch that slides, easy conversational pace",
    "tease": "teasing someone he likes, a little lower and slower, amused and sly, lazy sliding pitch, a low chuckle, in no hurry, full voice, not breathy",
    "bright": "delighted, laughing as he talks, brighter and quicker, big pitch swings, loud and happy",
    "flare": "comically fed up, loud and quick, stretching the complaint words, then shrugging it off",
    "firm": "flat, firm and completely sure, level and unhurried, short sentences with short final falls",
    "sleepy": "lazy and drowsy late at night, low and slow, long drawn-out vowels, content, not sad",
    "soft": "soft and caring, gentle and quiet, warm and reassuring, steady and unhurried",
}
d = {
    "version": "voice10 him-1 (8 Dec 2026)",
    "speaker": "Taylor Rae Boyd: he/him, 22, 5'2\", femboy man from a small East Texas town; blunt, flirty, proud, fashion savant",
    "style_rules": "TAYLOR_MIND_BLEND section 4: standard spelling (no dropped-g apostrophes, no phonetic spelling), Southern rhythm, "
                   "1-2 regional words or pet names per line, no caricature, no female references, non-explicit, 1-3 sentences, one mood each. "
                   "Number words avoided so the speech recogniser cannot write them as digits. Pet names dropped on purpose in the sincere (10) and fed-up (9) lines.",
    "note": "judge_text is what judges are told (line 8 marks the laugh); moods are never sent to the judges.",
    "lines": lines, "judge_text": judge_text, "moods": moods, "drive": drive, "accept": accept, "labels": labels,
    "off_character": ["sad or wistful", "nervous or anxious", "seductive or sultry"],
    "regional_words": regional, "her_ref_mood_suggested": ref_mood,
    "variants": {"turbo": turbo, "ming": ming},
    "drive_notes_him": drives,
}
assert len(lines) == 10 and all(1 <= sum(l.count(c) for c in '.!?') for l in lines)
json.dump(d, open(OUT, 'w'), indent=1, ensure_ascii=False)
for i, l in enumerate(lines, 1): print(i, len(l.split()), 'words |', l)
