"""E1 shared bits: the draw text (L0 + diagnostic L1, standard spelling) and the condition table."""
import json
ACC = '/workspace/taylor/accent'
E1 = f'{ACC}/e1'
LJ = json.load(open(f'{ACC}/lines.json'))
L0 = LJ['lines'][0]
L1 = "Well, I don't mind riding five miles in this heat, but my tire's been flat twice since Wednesday."
TEXT = L0 + ' ' + L1
SEEDS = list(range(1001, 1017))
QUIET = 'Audio is recorded from a quiet room.'                 # Higgs CLI default scene (examples/scene_prompts/quiet_indoor.txt)
PORCH = 'Audio is recorded on a front porch in a small town in rural East Texas.'
PROFILE = ('Young woman in her twenties, born and raised in a small town in rural East Texas, natural Southern drawl, '
           'clear and firm voice, relaxed and confident.')
HIGGS = {  # cond: (scene, speaker description or None, temperature)
    'smart': (QUIET, None, 0.8),
    'porch': (PORCH, None, 0.8),
    'prof07': (QUIET, PROFILE, 0.7),
    'prof10': (QUIET, PROFILE, 1.0),
}
DIA_CTX = 'Hey there. You the bike courier from that little town out in East Texas?'
DIA = {  # cond: (script, cfg, audio temperature)
    'plain': (f'[S1] {TEXT}', 2.0, 0.8),
    'ctx': (f'[S2] {DIA_CTX} [S1] {TEXT}', 2.0, 0.8),
}
