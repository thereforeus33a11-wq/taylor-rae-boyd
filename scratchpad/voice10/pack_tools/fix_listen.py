p = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice10/listen/LISTEN.md'
t = open(p).read()
rep = [
 ("- The young man is an anonymous 22-year-old American man from a licensed speech research collection. He is not a stranger to the checks: A and B also had to be clearly different from him.",
  "- The young man is an anonymous 22-year-old American man from a licensed speech research collection. A and B also had to pass the same \"clearly different\" check against him."),
 ("- A lighter version of C: heard as a woman 6 of 6, and robotic.",
  "- Another version of C, with all of the lowering done before the engine: heard as a woman 6 of 6, and robotic."),
 ("- A deeper version of C: man only 3 of 6, and flat. Most listeners got the mood on 0 of 10 lines.",
  "- A deeper version of C (8 semitones lower): man only 3 of 6, and flat. Most listeners got the mood on 0 of 10 lines."),
 ("- A lighter version of A: could be a teenager 3 of 3 on lines 1-5, and robotic.",
  "- A lighter version of A (pitch raised 2 semitones): could be a teenager 3 of 3 on lines 1-5, and robotic."),
]
for a, b in rep:
    assert t.count(a) == 1, a[:40]
    t = t.replace(a, b)
open(p, 'w').write(t)
print('ok')
