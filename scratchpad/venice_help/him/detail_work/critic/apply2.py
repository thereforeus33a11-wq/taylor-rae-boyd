P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/HIM_DETAILS.md'
s=open(P,encoding='utf-8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,(s.count(old),old[:70])
    s=s.replace(old,new)
rep("| White hair, lit / highlight / shade | #E8D8D8 / #F4E6E6 / #BFAFB0 |",
"| White hair, lit / highlight / shade | #E8D8D8 / #F4E6E6 / #BFAFB0 |\n| Nape hair tips in shadow (added by critic) | #79696F to #806E73 |")
rep("| Sclera | #E8DBE0 (#E2D5D9 to #EEE2E3) |",
"| Sclera | #E8DBE0 (#E2D5D9 to #EEE2E3) |\n| Sclera lid-shadow band, top of each eye-white (added by critic) | #9E9298 to #B4A9AE |")
rep("5. **One** long thin strand hangs in front of **his left ear**. It is white, then crimson in its last third, and ends at his left shoulder.",
"5. **One** long thin strand hangs in front of **his left ear**. It is white, then crimson in its last third, and ends at his left shoulder. It hangs free beside the neck, about 40 px outside the choker, and never lies on the neck or choker (added by critic).")
rep("- **Septum ring style:** no bead or clasp is visible, so seamless and clicker can't be told apart.",
"- **Septum ring style:** no bead or clasp is visible, so seamless and clicker can't be told apart.\n- **Ear hoop finish (added by critic):** the ear hoops are drawn as dark, high-contrast chrome and read darker than the septum ring and navel skull. Best reading: the same polished silver/steel, rendered with dark reflections (medium confidence); a deliberate gunmetal finish can't be ruled out.")
open(P,'w',encoding='utf-8').write(s)
print('ok')
