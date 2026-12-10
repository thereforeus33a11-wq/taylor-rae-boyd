"""Baseline register counts over the mind audit's live brain calls (no network, no key).

Reads mind_audit/live/runs/E{1,2,3}/run.json, splits every main brain call into its <mind> thought and <say> lines,
and counts the markers the voice/depth design proposes to measure. Prints a table and writes baseline.json.
The lexicons here are measurement only: nothing in the app ever writes these words into his thought or mouth.
Usage: python3 -I register_baseline.py RUNS_DIR OUT_JSON
"""
import json, re, sys

RUNS, OUT = sys.argv[1], sys.argv[2]

W = lambda *xs: re.compile(r"(?<![\w'])(" + "|".join(xs) + r")(?![\w'])", re.I)
LEX = {
    # East Texas words and grammar a 22-year-old from there actually uses
    'regional': W(r"y'?all", r"all y'?all", r"fix(?:ing|in'?) to", r"finna", r"might could", r"ain'?t", r"reckon", r"welp",
                  r"yonder", r"lord", r"buggy", r"coke", r"tump(?:ed)? over"),
    # online / Gen Z / queer internet register
    'online': W(r"be so for real", r"for real", r"fr", r"ngl", r"lowkey", r"highkey", r"it'?s giving", r"giving", r"ate", r"mother",
                r"slay(?:ed)?", r"serv(?:e|ing|ed)", r"clock(?:ed)?", r"gag(?:ged|ging)?", r"delulu", r"unhinged", r"feral",
                r"rent free", r"the ick", r"mid", r"not me", r"the way (?:he|she|they|you|it|that)", r"i'?m crying", r"screaming",
                r"bestie", r"sis", r"girlie", r"girlies", r"iykyk", r"vibe", r"a vibe", r"main character", r"pick me", r"touch grass",
                r"istg", r"lmao", r"idk", r"rn", r"tbh", r"bc", r"cunty", r"periodt?", r"no bc", r"say less", r"bet"),
    'pet': W(r"sugar", r"hon", r"honey", r"darlin'?g?", r"baby", r"babe", r"girl", r"sweetheart", r"sweetie"),
    # sayings that read old (church-lady / grandpa similes)
    'old_saying': W(r"bless (?:your|her|his|its|their) heart", r"hens'? teeth", r"sewing machine", r"homemade soap",
                    r"question mark", r"my foot", r"poor thing", r"well I never", r"madder than", r"happy as a"),
    # home wells: East Texas life, as concrete nouns
    'home': W(r"texas", r"back home", r"east texas", r"the pines", r"piney", r"porch", r"window unit", r"church", r"baptist",
              r"swimming hole", r"county line", r"dry county", r"gulf", r"pollen", r"the shop", r"my bike", r"the hill", r"grandma",
              r"mama", r"sonic", r"whataburger", r"buc-?ee'?s", r"dairy queen", r"walmart", r"feed store", r"homecoming", r"mums?",
              r"friday night", r"deer season", r"fire ants", r"humidity", r"tips and tears", r"kitchen table", r"fellowship hall"),
    # his femboy / queer self, said with pride
    'femboy': W(r"femboy", r"pretty boy", r"twink", r"hips", r"thighs", r"thigh-?highs?", r"skirts?", r"stockings", r"fishnets",
                r"crop", r"choker", r"nails", r"waist", r"straight boys?", r"the apps", r"grindr", r"queer", r"gay", r"slut", r"whore", r"bitch"),
    # clothes-first eye and his own work (archive, prices, lots, eras)
    'own_matter': W(r"denim", r"selvedge", r"levi'?s", r"edwin", r"helmut lang", r"hysteric glamour", r"listing", r"lot", r"auction",
                    r"archive", r"ledger", r"price", r"collar", r"hem", r"seam", r"zip fly", r"cut", r"silhouette", r"era", r"gown",
                    r"wing", r"eyeliner", r"jacket", r"tee", r"jeans", r"boots", r"fringe", r"septum"),
}
# patterns, not words
STALL_SAY = re.compile(r"^(?:say (?:it|more|the rest|that)\b|tell me (?:what|more)\b|yeah\?$|go on\b|get closer\b|what'?s got you\b|what do you want\b)", re.I)
MAKE_THEM = re.compile(r"\b(let them|make them|tell them to)\b", re.I)
FRAME_OPEN = re.compile(r"^\W*(?:(?:well )?look who|(?:oh,? )?(?:they'?re|they are) back|back\b|there they are|them again|forty minutes|"
                        r"\w+ (?:o'clock|fifty|forty|thirty|fifteen)|ten |two forty|midday|late and|nobody in view|camera|the dead of night|closed up)", re.I)
WANT_SAID = re.compile(r"\b(i want|want (?:you|them|your|their)|i'?d (?:let|have)|come here|get over here|your hands|on me)\b", re.I)
QUESTION_THEM = re.compile(r"\b(you|your|ya)\b.*\?$", re.I)

def split(content):
    th = re.findall(r"<mind>(.*?)</mind>", content, re.S)
    says = [s.strip() for s in re.findall(r"<say>(.*?)</say>", content, re.S)]
    return " ".join(t.strip() for t in th), says

calls = []
for run in ("E1", "E2", "E3"):
    for r in json.load(open(f"{RUNS}/{run}/run.json"))["results"]:
        for c in r["calls"]:
            if c.get("side") or not c.get("content"):
                continue
            th, says = split(c["content"])
            calls.append({"id": r["id"], "input": " || ".join(r["inputs"]), "thought": th, "says": says})

def has(k, s):
    return bool(LEX[k].search(s))

n = len(calls)
replies = [c for c in calls if c["says"]]
res = {"calls": n, "replies_with_speech": len(replies), "thoughts": sum(1 for c in calls if c["thought"])}
for k in LEX:
    res[f"reply_{k}"] = sum(1 for c in replies if has(k, " ".join(c["says"])))
    res[f"thought_{k}"] = sum(1 for c in calls if c["thought"] and has(k, c["thought"]))
res["reply_any_demographic"] = sum(1 for c in replies if any(has(k, " ".join(c["says"])) for k in ("regional", "online", "home", "femboy")))
res["reply_stacked_3plus"] = sum(1 for c in replies if sum(len(LEX[k].findall(" ".join(c["says"]))) for k in ("regional", "online", "pet", "old_saying")) >= 3)
res["reply_question_about_them"] = sum(1 for c in replies if any(QUESTION_THEM.search(s) for s in c["says"]))
res["reply_stall_any"] = sum(1 for c in replies if any(STALL_SAY.search(x) for x in c["says"]))
res["reply_states_a_want"] = sum(1 for c in replies if WANT_SAID.search(" ".join(c["says"])))
res["thought_make_them"] = sum(1 for c in calls if MAKE_THEM.search(c["thought"]))
res["thought_frame_opener"] = sum(1 for c in calls if c["thought"] and FRAME_OPEN.search(c["thought"]))
res["mean_says_per_reply"] = round(sum(len(c["says"]) for c in replies) / max(1, len(replies)), 2)
res["mean_words_per_say"] = round(sum(len(s.split()) for c in replies for s in c["says"]) / max(1, sum(len(c["says"]) for c in replies)), 2)
json.dump({"summary": res, "calls": calls}, open(OUT, "w"), indent=1)
for c in replies:
    if WANT_SAID.search(" ".join(c["says"])) or any(STALL_SAY.search(x) for x in c["says"]):
        print("  ", c["id"], "WANT" if WANT_SAID.search(" ".join(c["says"])) else "STALL", "|", " / ".join(c["says"])[:150])
for k, v in res.items():
    print(f"{k:32} {v}")
