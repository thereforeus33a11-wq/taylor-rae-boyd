import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("| **Order** (`neckTop` over `torso`) |", "| **Order** (`neckTop` over `torsoTop`) |")
rep("- **Plan and server:** no usual item comes off; no step that changes the opts object.",
    "- **Plan and server:** no usual item comes off; no step that changes a worn item's effective options (`holdStops`, §2.3).")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
