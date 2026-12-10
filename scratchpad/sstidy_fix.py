import sys
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def rep(path, pairs):
    p=B+path; s=open(p,encoding='utf-8').read()
    for a,b in pairs:
        n=s.count(a); assert n==1,(path,n,a[:60]); s=s.replace(a,b)
    open(p,'w',encoding='utf-8').write(s)
rep('rig2/amend/DELTAS_SELFSIGHT.md',[
("There is no separate request file for this row: BL_selfsight item 7 and its bus test carry it.",
 "Its request file is `hands_build/requests/H2_selfsight_bus.md` (filed 10 Dec: an H2 fix-round item, or a post-H29 follow-up if H2 has merged); BL_selfsight item 7 and its bus test carry it on BL's side."),
("| `rig2/life/requests/CANON_selfsight.md` | canon pass | SS-21 to SS-27 |\n",
 "| `rig2/life/requests/CANON_selfsight.md` | canon pass | SS-21 to SS-27 |\n| `hands_build/requests/H2_selfsight_bus.md` (new) | H2 (`js/senses.js`): fix round with `H2_bodylife_sense_kinds.md`, or a post-H29 follow-up if H2 has merged | SS-19 |\n"),
])
rep('rig2/life/BODY_LIFE_SPEC.md',[
("or as a post-H29 follow-up if H2 has merged; until a filed request carries it, it is a lead item.",
 "or as a post-H29 follow-up if H2 has merged; it is filed as `S/hands_build/requests/H2_selfsight_bus.md` (10 Dec)."),
])
rep('hands_build/requests/H2_selfsight_bus.md',[
("This is an H2 fix-round item, taken with `H2_bodylife_sense_kinds.md` (it only adds one table row and one switch case,\nso it can't break H2's own tests). That request predates self-sight, so it doesn't carry this kind.",
 "This is an H2 fix-round item, taken with `H2_bodylife_sense_kinds.md` (it only adds one table row and one switch case,\nso it can't break H2's own tests); if H2 merges before a fix round takes it, it is a post-H29 follow-up, as that\nrequest is. That request predates self-sight, so it doesn't carry this kind."),
("- existing tests unchanged (`touch.poke`, `self.result` and the body-life rows behave exactly as before).",
 "- existing tests unchanged (`touch.poke` and `self.result` behave exactly as before, and the body-life rows, if present,\n  as `H2_bodylife_sense_kinds.md` left them)."),
("When it can land: in H2's fix round, with `H2_bodylife_sense_kinds.md`. R16b",
 "When it can land: in H2's fix round, with `H2_bodylife_sense_kinds.md`, or as a post-H29 follow-up if H2 has merged. R16b"),
])
rep('rig2/life/MAKER_SPEC.md',[
("""  with only its uncovered explicit-zone pixels filled (sheer and cut-outs over the zone count as uncovered), from a
  held, reported state (SELF_SIGHT §6.1), and the self-view words for the preview merged; nothing about his body is
  withheld from him (SELF_SIGHT §6); a picture of him with no usable mask is filled whole, and a frame that can't be
  masked isn't sent (SELF_SIGHT §6.1). The flat pattern view""",
"""  with only its uncovered explicit-zone pixels filled (sheer and cut-outs over the zone count as uncovered), from a
  held, reported state; a picture of him with no usable mask is filled whole, and a frame that can't be masked isn't
  sent (SELF_SIGHT §6.1). The self-view words for the preview are merged in, and nothing about his body is withheld
  from him (SELF_SIGHT §6). The flat pattern view"""),
])
print("ok")
