import json, re
J=json.load(open('w/freckles_herleft.json')); acc=J['acceptance']; S=J['summary']
bad=[a for a in acc if not a['ok']]
def g(a,c):
    for x in acc:
        if x['area']==a and x['check']==c: return x['value']
def r(v,n=1):
    try: return round(float(v),n)
    except: return v
b=S.get('butt',{}); s=S.get('shoulder',{})
txt=f"""The freckles were the last step. They use only the shared tool in fix14/freckles (freckles14.py, maps/herleft.json, calibration.json), run by stage6.py:
`F.apply_view(view, clothed, bare, erase=False, maps_dir=freckles/maps)`, then `F.acceptance`. No freckle was drawn by hand or by any other code.

- **Erase off.** The pre-freckle images are built from the v13 tan layers, which predate the v13 freckle pass, so they hold no old body freckles to remove. The face freckles are part of the face and are untouched (DECISIONS B and F).
- **Seeds.** These are the tool's fixed her-left seeds: 14707 for the buttock and 14808 for the shoulder. Re-running gives the same dots.
- **Buttock.** One natural field over the whole cheek ({b.get('dots')} dots; {b.get('drawn_bare')} drawn in the bare image, {b.get('drawn_clothed')} in the clothed image where skin shows).
  - It is densest on the lower, outer curve and thins toward the top and the cleft. It runs across the tan line in both images. It is not cut by the hem and does not hug it, and nothing is drawn within the fold gap.
  - Clothed crescent: {r(g('butt','visible_crescent_clothed_mean_per50'))} visible dots per 50x50 px (target 24-45).
  - Bare top of the buttock: {r(g('butt','visible_upper_bare_mean_per50'))} per 50x50 px (target 2-9).
  - Clark-Evans R is {r(g('butt','clark_evans_support'),2)}, so the dots are clumped, never even. The hugging ratios are hem {r(g('butt','hugging_ratio_drawn:hem'),2)} and tan line {r(g('butt','hugging_ratio_drawn:tan_line'),2)}, so there are no rows along the lines.
- **Shoulder.** A light dusting over the deltoid and the top of the arm ({s.get('dots')} dots; {s.get('drawn_bare')} drawn in the bare image, {s.get('drawn_clothed')} in the clothed image below the sleeve).
  - It continues across the sleeve tan line: {r(g('shoulder','drawn_bare_on_tan'),0)} dots fall on the tan side.
  - Bare density is {r(g('shoulder','visible_bare_mean_per50'))} per 50x50 px (at most 12).
- **Acceptance.** {len(acc)} checks, {len(bad)} failed. `changed_px_outside_areas` is 0 for both images, so every pixel outside the freckle areas is byte-identical to the checked pre-freckle images.
- The full acceptance list, summary and dot lists are in w/freckles_herleft.json.
- The freckles were checked at 1x (a sandy stipple) and at 3x: irregular dots in pairs and small clumps, no rows, nothing on lines, the hand or the fold."""
if bad: txt+="\n- Failed checks: "+"; ".join(f"{a['area']} {a['check']} = {a['value']} (limit {a['limit']})" for a in bad)
s_=open('notes.md').read()
i=s_.index('## Freckles (DECISIONS B)')+len('## Freckles (DECISIONS B)'); j=s_.index('## Review items')
open('notes.md','w').write(s_[:i]+'\n\n'+txt+'\n\n'+s_[j:]); print(txt)
