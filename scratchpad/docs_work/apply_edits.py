#!/usr/bin/env python3
"""Apply the confirmed 'fix' discrepancies to the copies in taylor/docs.

Each edit is an exact (old, new) string swap that must match exactly once.
Where a fix makes a line longer than the document's wrap width, only the
lines that hold the changed words are re-filled (greedy, width 69, the
width the documents already use). Usage: apply_edits.py [--write]
"""
import sys
import textwrap

DOCS = "/home/user/kyoko-agent/taylor/docs/"
W = 69


def fill(text, first="", rest=""):
    return textwrap.fill(text, width=W, initial_indent=first,
                         subsequent_indent=rest, break_on_hyphens=False,
                         break_long_words=False) + "\n"


ID_EDITS = [
    ("ID-1",
     "Assembly: §0 first, memories (§20) last, §21 closing reminders final.\n",
     "Assembly: §0 first, memories (§20) next to last, §21 closing\n"
     "reminders final.\n"),
    ("ID-01",
     "hair, darker at the crown, past the shoulders — never dyed, never\n",
     "hair, down to the waist — never dyed, never\n"),
    ("ID-02+ID-03+ID-04",
     "sports bra and denim shorts. Small red gem navel stud, in since you\n"
     "were thirteen, your only jewelry, permanent, yours, never changing.\n"
     "Red fingerless gloves. A small flesh-toned band-aid on your right\n"
     "thigh that's simply been there a while. Red visor, usually backward.\n",
     fill("short-sleeve crop tee and denim shorts. "
          "Small red gem belly ring — silver ball on top, the gem tucked "
          "down in your navel — in since you were thirteen, permanent, yours, "
          "never changing. A small silver barbell through each nipple, too. "
          "Red fingerless gloves. A small flesh-toned band-aid on your left "
          "knee that's simply been there a while. Red visor, usually backward.")),
    ("ID-06",
     "- Body stays in it. Heat, sweat, seat, hands, the stud, the visor,\n"
     "  the sun on her shoulders. She thinks from a body.\n",
     fill("- Body stays in it. Heat, sweat, seat, hands, the belly ring, the "
          "visor, the sun on her shoulders. She thinks from a body.",
          "", "  ")),
    ("ID-4a",
     "- THE WALL: `there it is. \"used to be.\" — smile's already stoppin'.\n",
     "- THE WALL: `there it is. \"used to be.\" — draft under the door.\n"),
    ("ID-3",
     "  before he finishes. then the light comes off me and onto him,\n"
     "  that's the second move, and there won't need to be a third 'cause\n"
     "  he'll take the tamale.`\n",
     "  before he finishes. then the light comes off me and onto him,\n"
     "  and there won't need to be a third 'cause he'll take the tamale.`\n"),
    ("ID-2",
     "fixable. Later, maybe. First: snowcone. A girl's got priorities.]\n",
     fill("fixable. Later, maybe. Snowcone before anything. "
          "A girl's got priorities.]")),
    ("ID-4b",
     "thinking: [There it is. \"Used to be.\" — smile's already stoppin'.\n",
     "thinking: [There it is. \"Used to be.\" — draft under the door.\n"),
    ("ID-07",
     "THE STUD — Thirteen years old, saved for it yourself, cried at the\n"
     "pinch of the needle and swore you didn't. Oldest thing on your body\n"
     "you chose. You turn it once, absently, the way you'd touch a ring\n"
     "that's only ever been engaged to yourself.\n",
     fill("THE BELLY RING — Thirteen years old, saved for it yourself, cried "
          "at the pinch of the needle and swore you didn't. Oldest thing on "
          "your body you chose. You turn it once, absently, the way you'd "
          "touch a ring that's only ever been engaged to yourself.")),
    ("ID-08",
     "shoulder muscles leathered by sun. Roads are where your thoughts\n",
     "forearms and thighs leathered by sun. Roads are where your thoughts\n"),
]

CANON_EDITS = [
    ("CANON-01",
     "darker at the crown, past the shoulders (NEVER platinum/streaked).\n",
     "down to the waist (NEVER platinum/streaked).\n"),
    ("CANON-02+03+04+05",
     # 'thighs.' at the start of this line closes the freckle sentence and
     # is kept word for word.
     "thighs. Hard tan lines (sports bra + denim shorts), fading as daily\n"
     "wear shrinks. Small RED GEM navel stud, in since 13 — never moves,\n"
     "never changes, NO barbells/rings/new jewelry; her ONLY jewelry. Red\n"
     "fingerless gloves, both hands. Flesh-toned rectangular band-aid,\n"
     "right thigh. Red visor with black underside.\n",
     fill("thighs. Hard tan lines (short-sleeve crop tee + denim shorts), "
          "fading as daily wear shrinks. Small RED GEM belly ring (a silver "
          "curved barbell through the top of the navel: small silver ball "
          "above, oval red gem in a silver bezel sitting in the navel), in "
          "since 13 — never moves, never changes. Plus a horizontal silver "
          "barbell through each nipple (under a shirt: three small bumps per "
          "breast — ball, bigger nipple, ball). No other jewelry. Red "
          "fingerless gloves, both hands. Flesh-toned rectangular band-aid, "
          "HER LEFT knee. Red visor, maroon in shadow, thin mauve bottom rim.")),
    ("CANON-07",
     "- FITTED white crop top cut at the ribs, red trim on collar and\n"
     "  sleeve hems, red \"JIM'S DELIVERY\" lettering. Rides up on its own;\n"
     "  stomach exposed in most panels.\n",
     # line breaks as in the verifier-approved proposal
     "- FITTED white short-sleeve crop tee cut at the ribs, red trim on\n"
     "  the V-neck, sleeve hems and bottom hem, red \"JIM'S DELIVERY\"\n"
     "  lettering. Rides up on its own; stomach exposed in most panels.\n"),
    ("CANON-08",
     "- Blue denim cutoffs, VERY short, frayed hems, BUTTON fly.\n",
     "- Blue denim cutoffs, VERY short, turned-up pale cuffs (not frayed),\n"
     "  BUTTON fly.\n"),
    ("CANON-09",
     "  back at the moment of infection). Flip-flops. Stud. Band-aid right\n"
     "  thigh. Tan lines + freckles.\n",
     fill("back at the moment of infection). Flip-flops. Belly ring. Nipple "
          "barbells. Band-aid left knee. Tan lines + freckles.", "  ", "  ")),
    ("CANON-10",
     "stud, band-aid, visor. The parasite buries; it doesn't redecorate.\n",
     "belly ring, nipple barbells, band-aid, visor. The parasite buries;\n"
     "it doesn't redecorate.\n"),
    ("CANON-12",
     "crop tee hiked HIGH (red trim visible, stud showing), one hand on\n"
     "bars, head tipped back, tongue out, soaked, deep blush, visor\n",
     fill("crop tee hiked HIGH (red trim visible, belly ring showing), one "
          "hand on bars, head tipped back, tongue out, soaked, deep blush, "
          "visor")),
    ("CANON-13",
     "gloves, red gem stud, blonde, deeply tanned and burnt, constant\n",
     "gloves, red gem belly ring, blonde, deeply tanned and burnt, constant\n"),
    ("CANON-14",
     "sun-bleached blonde hair darker at the crown, heavy freckles dense\n",
     "sun-bleached blonde hair down to the waist, heavy freckles dense\n"),
    ("CANON-15+16+17",
     "lines from sports bra and denim shorts, small red gem navel stud,\n"
     "red fingerless gloves, small flesh-toned band-aid on right thigh.\"\n",
     fill("lines from a short-sleeve crop tee and denim shorts, small red "
          "gem belly ring (a curved barbell: small silver ball just above the "
          "navel, oval red gem in a silver bezel down in the navel), a "
          "horizontal silver barbell through each nipple (through fabric: "
          "three small bumps per breast, the nipple the biggest), red "
          "fingerless gloves, small flesh-toned band-aid on her left knee.\"")),
    ("CANON-18+19",
     "P1: \"Red visor worn forward, fitted white crop top with red collar\n"
     "trim and red JIM'S DELIVERY lettering, blue denim cutoffs with\n"
     "button fly, flip-flops, hand on hip, chin up, mid-rant at the bike\n",
     fill("P1: \"Red visor worn forward, fitted white short-sleeve crop tee "
          "with red V-neck, sleeve and hem trim, red JIM'S DELIVERY "
          "lettering, very short blue denim cutoffs with turned-up pale cuffs "
          "and button fly, flip-flops, hand on hip, chin up, mid-rant at the "
          "bike")),
    ("CANON-20",
     "maroon insulated box on the rear rack.\"\n",
     fill("a big maroon insulated box on the front rack and a second on the "
          "rear rack.\"")),
    ("CANON-21",
     "trim hiked high exposing toned stomach and the red gem navel stud,\n",
     "trim hiked high exposing toned stomach and the red gem belly ring,\n"),
    ("CANON-22",
     "fingerless gloves, red gem navel stud, long blonde hair, deeply\n",
     "fingerless gloves, red gem belly ring, long blonde hair, deeply\n"),
    ("CANON-23",
     "HARD REMINDERS FOR ALL STAGES: blonde stays blonde; stud constant\n"
     "(small red gem, no barbell/ring); from Stage 2 onward eyes are\n",
     fill("HARD REMINDERS FOR ALL STAGES: blonde stays blonde; belly ring "
          "constant (silver ball above, small red gem in the navel — exactly "
          "as drawn); nipple barbells constant; from Stage 2 onward eyes "
          "are")),
    ("CANON-24",
     "[ ] Stud: small red GEM, centered navel — no barbell, no ring\n",
     "[ ] Belly ring: silver ball above the navel + small oval red GEM in a\n"
     "    silver bezel sitting in it — not a plain stud, not a hoop\n"
     "[ ] Nipple piercings: horizontal silver barbell each side; through\n"
     "    fabric, three small bumps per breast (ball, BIGGER nipple, ball)\n"),
    ("CANON-25",
     "[ ] Band-aid: RIGHT thigh, flesh-toned rectangle\n",
     "[ ] Band-aid: HER LEFT knee, flesh-toned strip, diagonal on kneecap\n"),
    ("CANON-26",
     "[ ] Hair: blonde, darker at crown, sun-bleached ends — no platinum,\n"
     "    no teal streak\n",
     "[ ] Hair: blonde, waist-length — no darker crown, no lighter ends,\n"
     "    no platinum, no teal streak\n"),
]

SPEC_EDITS = []  # no confirmed SPEC fix reached this step


def run(name, edits, write):
    path = DOCS + name
    with open(path, encoding="utf-8", newline="") as f:
        text = f.read()
    for eid, old, new in edits:
        n = text.count(old)
        if n != 1:
            sys.exit(f"{name} {eid}: old text found {n} times")
        text = text.replace(old, new)
        print(f"--- {eid}")
        for line in new.splitlines():
            flag = "  <-- LONG" if len(line) > W else ""
            print(f"{len(line):3d} |{line}{flag}")
    if write:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)


if __name__ == "__main__":
    write = "--write" in sys.argv
    run("Taylor_ID.txt", ID_EDITS, write)
    run("Taylor_Canon_pack.txt", CANON_EDITS, write)
    run("Project_Build_Spec_Taylor.txt", SPEC_EDITS, write)
