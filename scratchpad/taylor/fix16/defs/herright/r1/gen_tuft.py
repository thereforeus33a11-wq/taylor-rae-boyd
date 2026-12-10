"""OPTIONAL lead-decision proposal (spec E, review D7): 4 fine cream wisps that cross the bare mons contour by 2-4 px.
NOT part of the definition layer: hair is lighter than the outline it crosses, so gate D (never lighten) and G (ink
colour) cannot apply. Rendered with defline (guard false, clip none) onto bare_v14; composite it after the defs layer
(or hand it to the outline job, P6). Colours = spec E (cores #E4D0AA, edges #C4A886)."""
import json
H='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/herright'
W=[[[986,1036],[988.5,1041.5],[991.5,1047],[995,1053]],
   [[983,1058],[985.6,1063.5],[988.6,1069],[992,1074]],
   [[981,1079],[983.6,1085],[986.6,1090.5],[990.4,1095.5]],
   [[980,1100],[982.4,1105.5],[985.4,1111],[989.3,1116]]]
items=[]
for i,p in enumerate(W):
    items.append(dict(type='line',name=f'tuft_edge_{i+1}',curve='spline',points=p,widths=[0.3,0.9,1.1,1.05,0.8,0.45,0.15],
                      color=[196,168,134],opacity=0.75,blend='ink',guard=False,clip='none'))
for i,p in enumerate(W):
    items.append(dict(type='line',name=f'tuft_core_{i+1}',curve='spline',points=p,widths=[0.2,0.55,0.7,0.65,0.5,0.3,0.1],
                      color=[228,208,170],opacity=0.9,blend='ink',guard=False,clip='none'))
json.dump({'view':'herright_bare','note':__doc__,'items':items},open(f'{H}/tuft_proposal/bare_tuft_wisps_strokes.json','w'),indent=1)
