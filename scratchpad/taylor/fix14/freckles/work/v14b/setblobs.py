"""Replace the blobs list that follows a marker in make_views.py with the JSON list given on the command line
(keeps the list's own indentation)."""
import sys, json
p = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles/make_views.py"
key = sys.argv[1]
blobs = json.loads(sys.argv[2])
s = open(p).read()
a = s.index(key)
a = s.index("blobs=[", a)
ind = s[s.rindex("\n", 0, a) + 1:a]
end = "\n" + ind + "],\n"
b = s.index(end, a) + len(end)
lines = ["blobs=["]
for bl in blobs:
    note = bl.pop("note", "")
    items = ", ".join(f"{k}={json.dumps(v)}" for k, v in bl.items())
    lines.append(f"{ind}    dict({items}),{'     # ' + note if note else ''}")
lines.append(ind + "],\n")
s = s[:a] + "\n".join(lines) + s[b:]
open(p, "w").write(s)
