"""Write one prompt file per face slot into rig_him/face/prompts/<slot>.txt.
python3 prompts.py   (idempotent; retries get their own files <slot>__t2.txt written by hand or by gen_face.py --suffix)"""
import os
FACE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'face')
PD = os.path.join(FACE, 'prompts')

KEEP = (
    "Edit this image of Taylor, a 22-year-old adult man (he/him): an anime-style illustration of a slim, androgynous "
    "grown man with an adult face. Change ONLY what is described under CHANGE. Keep everything else exactly as in the "
    "input image: the same framing, head size, head position and slight head tilt; the same short spiky warm off-white "
    "hair; the jet-black jagged fringe that falls over his right eye (the eye on the LEFT side of the image); the small "
    "crimson lock above his left temple (RIGHT side of the image); the long white strand that turns crimson at its tip; "
    "the same plum-violet eyes with black winged cat-eye liner and rose-mauve eyeshadow; the dark straight brows; the "
    "dense freckles across his nose and cheeks and the pink blush; exactly two small dark moles under his left eye (RIGHT "
    "side of the image) and none under the other eye; every piercing in the same place: the silver septum ring, the two "
    "black snake-bite studs under his lower lip (one near each mouth corner), the black vertical barbell through his left "
    "eyebrow (RIGHT side of the image), the silver ear hoops and the black ball stud at the top of the ear on the RIGHT side of the image; "
    "the black choker, the black off-shoulder shirt, the flat grey background, the clean line art, colours, cel shading "
    "and lighting. Keep his adult proportions and the same jaw and chin shape; do not make him look younger. "
    "CHANGE: ")

EXPR = {  # 12 expressions, eyes open (neutral = the canon itself, no call)
    'x_smile': "a relaxed, warm closed-mouth smile: the corners of his mouth turned up, cheeks lifted a little; his eyes "
               "stay open, a touch softer; brows relaxed and level.",
    'x_grin': "a wide, cocky grin showing his upper teeth: the corners of the mouth pulled up and back, cheeks raised, eyes "
              "open and slightly narrowed by the cheeks; brows relaxed.",
    'x_laugh': "he is laughing out loud: mouth wide open in a hearty laugh showing his upper teeth and a little tongue, "
               "cheeks raised, eyes still open but narrowed into happy crescents, brows lifted a little.",
    'x_angry': "angry: brows pulled down hard and together into a scowl, eyes narrowed into a hard glare at the viewer, "
               "mouth a tight frown with the lips pressed and the corners down.",
    'x_annoyed': "annoyed and unimpressed: a flat half-lidded stare at the viewer, one brow lowered a little more than the "
                 "other, mouth a flat line pulled to one side.",
    'x_sad': "sad: the inner ends of his brows raised and drawn together, eyelids a little lowered with his gaze dropping "
             "slightly downward, the corners of his mouth turned down. Restrained and grown-up, no tears.",
    'x_shy': "shy: he glances away toward the right edge of the image with a small closed-mouth smile; the head itself "
             "does not turn; brows slightly raised; the blush a little deeper. A grown man's bashful look, not childish.",
    'x_smug': "smug: a lazy, lopsided half-smirk with only one corner of his mouth (the corner on the RIGHT side of the "
              "image) pulled up, lips closed; heavy half-lidded eyes looking straight at the viewer; the eyebrow on the "
              "RIGHT side of the image raised slightly, its barbell moving with it. Cocky and self-satisfied.",
    'x_surprised': "surprised: brows raised high, eyes opened wide with white showing above the irises, mouth slightly "
                   "open in a small round 'oh'.",
    'x_think': "thinking: eyes looking up and toward the right edge of the image, lips pressed together and pulled "
               "slightly to one side, one brow slightly lowered. The head does not turn.",
    'x_worried': "worried: brows raised and drawn together in the middle, eyes open a little wider, mouth a small tense "
                 "line with the corners turned down.",
    'x_pout': "a sulky pout: his lower lip pushed out a little further, the mouth corners turned down, lips still closed, "
              "brows lowered and drawn together, glaring at the viewer from under the lowered brows. No puffed cheeks.",
}
EYES = {  # on the neutral face
    'e_half': "his eyelids are lowered to half closed, heavy and drowsy: the upper lids now cover the top half of the "
              "irises. Mouth and brows unchanged.",
    'e_wide': "his eyes are opened wide: the upper lids lifted so the whole round irises show, with a little white above "
              "them. Mouth and brows unchanged.",
    'e_closed': "his eyes are gently closed: relaxed closed eyelids, the black liner and lashes lying along the closed lid "
                "line as in the middle of a blink, the wing tips still visible. Mouth and brows unchanged.",
}
MOUTH = {  # on the neutral face, for lip-sync
    'v_talk': "his mouth is slightly open and relaxed, mid-sentence: a small gap between the lips with a hint of the "
              "upper teeth. Eyes and brows unchanged. The snake-bite studs stay just under the lower lip.",
    'v_A': "his mouth is open as when saying 'ah': the jaw dropped a little, an open mouth showing the upper teeth and a "
           "little of the tongue. Eyes and brows unchanged. The snake-bite studs stay just under the lower lip.",
    'v_E': "his mouth is open as when saying 'ee': lips stretched sideways, both rows of teeth showing slightly apart. "
           "Eyes and brows unchanged. The snake-bite studs stay just under the lower lip.",
    'v_F': "his upper front teeth rest on his lower lip, as when saying 'f'. Eyes and brows unchanged. The snake-bite "
           "studs stay just under the lower lip.",
    'v_O': "his mouth forms a rounded open 'oh' shape. Eyes and brows unchanged. The snake-bite studs stay just under "
           "the lower lip.",
    'v_U': "his lips are pushed forward into a small round pucker as when saying 'oo', almost closed. Eyes and brows "
           "unchanged. The snake-bite studs stay just under the lower lip.",
}
CLOSED = "his eyes are gently closed, as in the middle of a blink: relaxed closed eyelids with the black liner and lashes " \
         "lying along the closed lid line, the wing tips still visible. Keep his mouth, his brows and the rest of this " \
         "expression exactly as they are in the input image; only the eyes close."
C_SLOTS = ['angry', 'annoyed', 'grin', 'pout', 'sad', 'shy', 'smile', 'smug', 'surprised', 'think', 'worried']


def all_prompts():
    d = {}
    for k, v in {**EXPR, **EYES, **MOUTH}.items():
        d[k] = KEEP + v
    for e in C_SLOTS:
        d['c_' + e] = KEEP + CLOSED
    return d


if __name__ == '__main__':
    os.makedirs(PD, exist_ok=True)
    for k, v in all_prompts().items():
        open(os.path.join(PD, k + '.txt'), 'w').write(v + '\n')
    print(len(all_prompts()), 'prompts in', PD)
