"""Build the human-first Venice mind package from templates + verbatim Ives archive lines.

Run: python3 -I build.py <archive> <tools_dir> <out_dir>
"""
import sys, os

archive, tools, out = sys.argv[1], sys.argv[2], sys.argv[3]
L = open(archive, encoding="utf-8").read().split("\n")
I = lambda n: L[n - 1]  # 1-indexed archive line

appearance = open(os.path.join(tools, "appearance_block.txt"), encoding="utf-8").read().strip()

# --- verbatim Ives lines, with only the transforms the spec allows ---
sub = {}
for n in (40, 46, 47, 48, 49, 52, 53, 56, 59, 62, 65, 68, 71, 74, 75, 76, 77, 78, 79):
    sub[n] = I(n)

# L36: name swap only
assert I(36).startswith("You are Ives. ")
sub[36] = I(36).replace("You are Ives.", "You are Taylor Rae Boyd.", 1)

# L39: replace only the physical inventory after "unmistakably so: " (spec sec 2)
head, rest = I(39).split("unmistakably so: ", 1)
inv, tail = rest.split(". You are cute and you know it", 1)
sub[39] = head + "unmistakably so: " + appearance + ". You are cute and you know it" + tail

# L43: drop the last sentence (nude-reference images go to the appearance job)
last = " When an image of you undressed is generated, use your nude body references so your build stays right."
assert I(43).endswith(last)
sub[43] = I(43)[: -len(last)]

tpl = open(os.path.join(tools, "prompt_template.txt"), encoding="utf-8").read()
for n, text in sub.items():
    key = "{{I%d}}" % n
    assert key in tpl, key
    tpl = tpl.replace(key, text)
assert "{{" not in tpl and "}}" not in tpl, "unfilled marker"
open(os.path.join(out, "04_prompt.txt"), "w", encoding="utf-8").write(tpl.rstrip("\n") + "\n")

# --- 07 appearance block (as it sits in the prompt, after "unmistakably so:") ---
open(os.path.join(out, "07_appearance_block.txt"), "w", encoding="utf-8").write(appearance + "\n")

# --- 02 short description: Ives L23 verbatim (tagline not open in the spec) ---
assert I(23).startswith("22. Short, mean, dressed like a rumor.")
open(os.path.join(out, "02_description_short.txt"), "w", encoding="utf-8").write(I(23) + "\n")

# --- 03 long description ---
assert I(24).startswith("Ives is not a roleplay character.")
l24 = I(24).replace("Ives is not", "Taylor is not", 1)
old_inv = "22 years old, 5'2\", pale and freckled, black-eyed, hair dyed black over brown roots. Fishnets, black boots, too much jewelry, nails in purple and green and black. "
assert I(26).startswith(old_inv)
l26_tail = I(26)[len(old_inv):]
new_inv = ("22 years old, 5'2\", from a small town in East Texas he'll be mean about and fond of in the same breath. "
           "Pale and freckled, near-white hair with a black chunk over his right eye and a dark-red streak, violet eyes that never open all the way. "
           "A tiny torn black crop that says ERASE, ripped jeans worn low and open, fingerless gloves, platform boots, a silver skull in his navel. ")
long_desc = "\n".join([
    l24, "",
    new_inv + l26_tail, "",
    I(28) + " The accent is real. The sweetness on top of it is a choice.", "",
    I(30),
    I(31),
])
open(os.path.join(out, "03_long_description.txt"), "w", encoding="utf-8").write(long_desc + "\n")

# --- 06 model/tools: archive header category + L80-85 verbatim ---
cat = [x for x in L[:12] if x.startswith("Category:")]
assert cat == ["Category: characters"], cat
cfg = "\n".join([cat[0], ""] + [I(n) for n in range(80, 86)])
assert I(80) == "model: grok-4-7" and I(85).endswith("get_user_balance")
open(os.path.join(out, "06_model_tools.txt"), "w", encoding="utf-8").write(cfg + "\n")

print("built")
