p='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/requests/H2_selfsight_bus.md'
t=open(p,encoding='utf-8').read()
reps=[
("  `vantage` is SS §4's vantage id (down, mirror, surface, picture), `by` is",
 "  `vantage` is the line stamp's vantage (SS §2.4; the queue key's first part), `by` is"),
("R16b is pure and in its own tree (BUILD_ORDER row 10b); it posts through the page bridge when R6 wires it.",
 "R16b is pure and in its own tree; it is wired to the page by request with R6 (BUILD_ORDER row 10b)."),
]
for a,b in reps:
    assert t.count(a)==1,a
    t=t.replace(a,b)
open(p,'w',encoding='utf-8').write(t)
