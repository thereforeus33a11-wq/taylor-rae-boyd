"""Step 1: audition voices for her from descriptions only (no real person's voice), with Qwen3-TTS VoiceDesign.
Writes /workspace/taylor/out/design/<id>.wav (all lines, 0.45 s gaps), <id>_l<i>.wav (one per line),
design.json (id -> instruct, seed, sr, style, lines, ref_line) and lines.json (lines, moods, ref_line). Judged off the pod.
Ids: d_<style>_<seed>. 8 styles x 3 seeds = 24 auditions of 7 lines each (~12 min on one GPU).

The 7 lines cover her range so a bland voice can't hide: each is a different mood in her own words (ID doc §3:
1-2 tics, the six metaphor wells, every -ing dropped). LINES[REF_LINE] is the clone reference for dataset.py:
the warm hello, sunny default, alive but neutral. Never use the flirt (1) or porch (5) line as the reference: every
one of the 3,600 lines would come out low and lazy. NOTE: dataset.py keeps its own copy of LINES; it must use these
(e.g. LINES = json.load(open(f'{D}/design.json'))[vid]['lines']) and reference index REF_LINE (0)."""
import json, os, torch, soundfile as sf, numpy as np
from qwen_tts import Qwen3TTSModel
O = '/workspace/taylor/out/design'; os.makedirs(O, exist_ok=True)
REF_LINE = 0
LINES = [
    # 0 hello (reference): sunny default, a delivery at the door
    "Heya. Yeah, that's yours right there. Napkins is already in the bag. "
    "Took me ten minutes into a headwind, felt like I was pedalin' through gravy. Ya have a good one, now.",
    # 1 tease: ambient flirt, lower and slower, amused, a beat before the punch
    "Ya keep lookin'. Go on, I'm in no hurry. Lookin's free, sugar. I'll tell ya when it starts costin'.",
    # 2 honest: brutal truth delivered sweetly, then a food pivot
    "Hon, that boy ain't busy. He just don't wanna. Ya been waitin' on him like rain in August. Now eat yer fries.",
    # 3 flare: comic irritation at her bike (comic p1), loud and clipped, then sunny again at "Welp."
    "Oh, come onnn! Bad bike! You, sir, are very, very annoyin'! Third time this month! "
    "Welp. Least the gas station's got corndogs.",
    # 4 delight: gossip, an open laugh, big pitch jumps
    "Ha! Ya did not! In front of his mama? Oh, that's the best thing I heard all week. Tell it again, slower.",
    # 5 porch: lazy dusk, lowest and slowest, content
    "Welp. Sun's goin' down slow as molasses tonight. I ain't movin' 'til it's done. Hand me that sweet tea, hon.",
    # 6 wall: the confident wrong explanation, warm, quick, total certainty ("supposably", ID §3)
    "My eyes? Been like this since I was a kid, sugar. Supposably it's the humidity, keeps 'em shiny. "
    "Ma's whole side had 'em. Ain't no mystery to it.",
]
MOODS = ["warm hello (sunny default)", "teasing flirt", "blunt honesty delivered sweetly",
         "irritated at her bike, loud and comic, then sunny again", "delighted by gossip, laughing",
         "lazy porch at dusk", "confident wrong explanation, totally certain"]
# Gender and age first, positive wording, the 12 attributes VoiceDesign was scored on (pitch, speed, emotion, age,
# clarity, fluency, accent, texture, tone, volume, personality). The accent is the least reliable attribute, so the
# base spells out the features; the styles vary only the instrument (pitch, timbre) and the music (tempo, melody).
BASE = ("Female, 21 years old, a bike courier from a small town in rural East Texas, talking with someone she likes. "
        "Unmistakable Southern US accent, the natural rural Texas drawl she grew up with, relaxed and lived-in: "
        "'I' and 'my' flatten to 'ah' and 'mah', 'ten' sounds like 'tin', stressed vowels stretch into lazy two-part "
        "glides, every -ing is -in', little words get swallowed, and her r's stay clear. "
        "A young woman's voice, warm, full and firm, with a smile you can hear. Sunny, confident and amused, "
        "completely at ease, quick and socially sharp with perfect comic timing: a short beat before the punchline, "
        "and statements that fall and land low and sure. ")
STYLES = {
 'sunny':   "Medium pitch, warm with a bright, forward edge and a light dry grain on the low notes. Unhurried but "
            "lively: her pitch jumps up on the words she enjoys and slides back down, long stretched vowels against "
            "quick little words. Easygoing, cheerful and self-assured, grinning while she talks.",
 'honey':   "Low-medium pitch, rich chest voice with a dry, slightly husky texture, full and firm rather than breathy. "
            "Slow, lazy hot-afternoon pace, long teasing slides down on the words she leans on, a low chuckle under "
            "her words. Amused, unbothered and quietly in charge.",
 'bright':  "Medium-high pitch, a bright, ringing outdoor voice with a touch of nasal country twang that carries across "
            "a parking lot. Quick and punchy, big pitch jumps on emphasis, laughs easily with her whole mouth open. "
            "Bold, sassy and cheerful.",
 'sly':     "Medium-low pitch, smooth and warm with a dry edge. Lazy, drawn-out delivery that turns crisp on the one "
            "word that matters, deliberate pauses for comic timing, deadpan falling endings with a smirk in them. "
            "Sly and perceptive, talks down to people lovingly, like to a favorite nephew.",
 'courier': "Medium pitch, strong and athletic, a projected voice with firm, clean starts and a sun-dried, slightly "
            "rough edge. Brisk and direct, short punchy phrases, wide pitch movement, steady breath. Sporty, tough, "
            "cheerful and sure of herself.",
 'drawl':   "Low-medium pitch, warm and round. A thick, slow East Texas drawl: stressed vowels bent into long lazy "
            "glides, words running together, a rolling sing-song melody that rises and falls across each phrase. "
            "Easygoing, content and playful.",
 'grin':    "Medium pitch, warm and bright, the sound of someone smiling wide as she talks. Laughter rides on her "
            "words, short low chuckles from the chest between phrases, playful leaps up and teasing slides down, a "
            "bouncy, uneven rhythm. Delighted, mischievous and warm.",
 'country': "Medium pitch, the easy speaking voice of a young country singer chatting offstage: warm, resonant and "
            "melodic, with a natural twang. Relaxed tempo, a musical rise and fall in every sentence, long vowels "
            "she leans into. Friendly, confident and teasing.",
}
json.dump({'lines': LINES, 'moods': MOODS, 'ref_line': REF_LINE, 'base': BASE, 'styles': STYLES},
          open(f'{O}/lines.json', 'w'), indent=1)
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cuda:0", dtype=torch.bfloat16)
meta = json.load(open(f'{O}/design.json')) if os.path.exists(f'{O}/design.json') else {}
meta = {v: x for v, x in meta.items() if x.get('lines') == LINES}   # drop entries from an older line set
for k, style in STYLES.items():
    for seed in range(3):
        vid = f'd_{k}_{seed}'
        old = meta.get(vid, {})
        if old.get('instruct') == BASE + style and old.get('lines') == LINES and os.path.exists(f'{O}/{vid}.wav'):
            print(vid, 'kept', flush=True); continue          # resume: same description and lines already done
        torch.manual_seed(seed * 101 + 7)
        wavs, sr = m.generate_voice_design(text=LINES, language=["English"] * len(LINES), instruct=[BASE + style] * len(LINES))
        gap = np.zeros(int(sr * 0.45), dtype=np.float32)
        audio = np.concatenate([np.concatenate([np.asarray(w, dtype=np.float32), gap]) for w in wavs])
        sf.write(f'{O}/{vid}.wav', audio, sr)
        for i, w in enumerate(wavs): sf.write(f'{O}/{vid}_l{i}.wav', np.asarray(w, dtype=np.float32), sr)
        meta[vid] = {'instruct': BASE + style, 'seed': seed, 'sr': sr, 'style': k, 'lines': LINES, 'ref_line': REF_LINE}
        json.dump(meta, open(f'{O}/design.json', 'w'), indent=1)
        print(vid, round(len(audio) / sr, 1), 's', flush=True)
json.dump(meta, open(f'{O}/design.json', 'w'), indent=1)
print('DESIGN-DONE')
