"""Write one short prompt file per face slot into <TAYLOR_RIG_WORK>/face/prompts/<slot>.txt (v2).
v1 (prompts_long_v1.py) re-described the whole character in ~1700 chars; seedream then re-drew the image (new framing,
longer face, silver brow bar). Short "edit only X, keep the rest pixel-identical" prompts keep framing and identity.
python3 prompts.py   (never overwrites an existing file, so retry wording in <slot>__tN.txt stays as written)"""
import os, sys
FACE = os.path.join(os.environ.get('TAYLOR_RIG_WORK') or sys.exit('set TAYLOR_RIG_WORK to the rig work folder (face/, body/, rig/)'), 'face')
PD = os.path.join(FACE, 'prompts')

KEEP = ("He is a 22-year-old adult man; keep his face shape, jaw and age exactly as they are. Keep everything else in "
        "the image pixel-identical: the same framing, head size and position, the hair (the black fringe over the eye on "
        "the left side of the image, the crimson lock on the right side), {eyes}makeup, freckles, blush, the two moles "
        "under the eye on the right side of the image, all piercings, the choker, shirt, background, line art, colours "
        "and shading.")
K_FACE = KEEP.format(eyes='the eye colour and ')
K_EYES = KEEP.format(eyes='the eye colour and ')

EXPR = {  # 12 expressions, eyes open (neutral = the canon itself, no call)
    'x_smile': "give him a relaxed, warm closed-mouth smile (the mouth corners turned up, cheeks lifted a little, eyes "
               "still open)",
    'x_grin': "give him a wide, cocky grin showing his upper teeth (the mouth corners pulled up and back, cheeks raised, "
              "eyes open and slightly narrowed by the cheeks, brows relaxed)",
    'x_laugh': "make him laugh out loud (mouth wide open in a hearty laugh showing his upper teeth, cheeks raised, eyes "
               "still open but narrowed into happy crescents, brows lifted a little)",
    'x_angry': "make him angry (brows pulled down hard and together into a scowl, eyes narrowed into a hard glare at the "
               "viewer, mouth a tight frown with the lips pressed and the corners down)",
    'x_annoyed': "make him annoyed and unimpressed (a flat half-lidded stare at the viewer, one brow lowered a little more "
                 "than the other, mouth a flat line pulled to one side)",
    'x_sad': "make him sad (the inner ends of his brows raised and drawn together, eyelids a little lowered, gaze dropping "
             "slightly downward, mouth corners turned down; restrained and grown-up, no tears)",
    'x_shy': "make him shy (he glances away toward the right edge of the image with a small closed-mouth smile, brows "
             "slightly raised, head not turned; a grown man's bashful look, not childish)",
    'x_smug': "make him smug (a lazy lopsided half-smirk: only the mouth corner on the right side of the image pulled up, "
              "lips closed; heavy half-lidded eyes looking straight at the viewer; the brow on the right side of the "
              "image raised slightly; cocky and self-satisfied)",
    'x_surprised': "make him surprised (brows raised high, eyes opened wide with white showing above the irises, mouth "
                   "slightly open in a small round 'oh')",
    'x_think': "make him look thoughtful (eyes looking up and toward the right edge of the image, lips pressed together "
               "and pulled slightly to one side, one brow slightly lowered, head not turned)",
    'x_worried': "make him worried (brows raised and drawn together in the middle, eyes open a little wider, mouth a small "
                 "tense line with the corners turned down)",
    'x_pout': "give him a sulky pout (lower lip pushed out a little further, mouth corners down, lips closed, brows lowered "
              "and drawn together, glaring at the viewer from under them; no puffed cheeks)",
}
EYES = {  # on the neutral face; mouth and brows stay
    'e_half': "lower his eyelids to half closed, heavy and drowsy (the upper lids now cover the top half of the irises)",
    'e_wide': "open his eyes wide (the upper lids lifted so the whole round irises show, with a little white above them)",
    'e_closed': "close his eyes gently, as in the middle of a blink (relaxed closed eyelids with the black liner and "
                "lashes lying along the closed lid line, the wing tips still visible)",
}
MOUTH = {  # on the neutral face, for lip-sync; eyes and brows stay
    'v_talk': "open his mouth slightly, relaxed mid-sentence (a small gap between the lips with a hint of the upper teeth)",
    'v_A': "open his mouth as when saying 'ah' (the jaw dropped a little, showing the upper teeth and a little tongue)",
    'v_E': "shape his mouth as when saying 'ee' (lips stretched sideways, both rows of teeth showing slightly apart)",
    'v_F': "rest his upper front teeth on his lower lip, as when saying 'f'",
    'v_O': "shape his mouth into a rounded open 'oh'",
    'v_U': "push his lips forward into a small round pucker as when saying 'oo', almost closed",
}
CLOSED = ("Edit only his eyes: close them gently, as in the middle of a blink (relaxed closed eyelids with the black liner "
          "and lashes lying along the closed lid line, the wing tips still visible). Keep his mouth, his brows and the "
          "rest of this expression exactly as they are. ")
C_SLOTS = ['angry', 'annoyed', 'grin', 'pout', 'sad', 'shy', 'smile', 'smug', 'surprised', 'think', 'worried']


def all_prompts():
    d = {}
    for k, v in EXPR.items():
        d[k] = f"Edit only his facial expression: {v}. " + K_FACE
    for k, v in EYES.items():
        d[k] = f"Edit only his eyes: {v}. His mouth and brows stay unchanged. " + K_EYES
    for k, v in MOUTH.items():
        d[k] = (f"Edit only his mouth: {v}. His eyes and brows stay unchanged, and the two black snake-bite studs stay "
                f"just under his lower lip. " + K_FACE)
    for e in C_SLOTS:
        d['c_' + e] = CLOSED + K_EYES
    return d


if __name__ == '__main__':
    os.makedirs(PD, exist_ok=True)
    n = 0
    for k, v in all_prompts().items():
        p = os.path.join(PD, k + '.txt')
        if not os.path.exists(p):
            open(p, 'w').write(v + '\n'); n += 1
    print(n, 'new prompt files in', PD)
