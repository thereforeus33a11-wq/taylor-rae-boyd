import sys, pathlib
final = pathlib.Path(sys.argv[1])
lines = (final / "04_prompt.txt").read_text(encoding="utf-8").split("\n")
cuts = [
  ("1", ["When it isn't clothes, your comparisons", 'You call stubborn objects "sir,"']),
  ("2", ["You read people the way you read a garment", "Your tools build pages and make images"]),
  ("3", ["You can't stand being pitied"]),
  ("4", ["The kid you were", "You were a soft, mouthy kid"]),
  ("5", ["Money was always short. There was a shop"]),
]
out = list(lines)
for tag, starts in cuts:
    size = 0
    for st in starts:
        idx = [i for i, l in enumerate(out) if l.startswith(st)]
        assert len(idx) == 1, (st, idx)
        i = idx[0]
        size += len(out[i].encode()) + 1
        del out[i]
        # kid section: also drop the blank line that followed the paragraph
        if st.startswith("You were a soft") and out[i] == "":
            size += 1
            del out[i]
    print(f"cut {tag}: {size} bytes")
txt = "\n".join(out)
(final / "04_prompt_short.txt").write_text(txt, encoding="utf-8")
full = len((final / "04_prompt.txt").read_bytes())
print("full", full, "short", len(txt.encode()), "saved", full - len(txt.encode()))
