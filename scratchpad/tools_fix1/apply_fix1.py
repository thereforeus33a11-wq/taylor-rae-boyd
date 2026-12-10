#!/usr/bin/env python3
"""Fix round 1 for APPLIED_selfsight_B: exact, single-occurrence text replacements."""
import sys

S = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad"

EDITS = {}

# ---------------------------------------------------------------- LIVE_SIGHT_SPEC
EDITS[S + "/rig2/LIVE_SIGHT_SPEC.md"] = [
    # MUST: L6 row, MINOR exception
    (
        "a self-look sets the attention target on himself for `attend.js` and goes to the body, not to `/api/livesight/read` (until R16b's `selfView` exists the body answers with nothing, §20.2.2 item 1), and `gazeNow()` reports that self-target's `kind` (ARTICULATION_SPEC §12.12 as amended)",
        "a self-look sets the attention target on himself for `attend.js` and goes to the body, except under MINOR, when a self-look aimed at an explicit-zone landmark (genitals, butt) or a nipple sets no target, moves no drawn gaze and is logged `stoppedBy: 'minor'` with no region named (SELF_SIGHT §5.1, §7; ARTICULATION_SPEC §5.12); no self-look goes to `/api/livesight/read` (until R16b's `selfView` exists the body answers with nothing, §20.2.2 item 1), and `gazeNow()` reports that self-target's `kind` (ARTICULATION_SPEC §12.12 as amended)",
    ),
    # SHOULD: §20.5.9 note moved out of the list of sent sentences
    (
        "look closer when you want.\" This is the only sentence about his sight of himself (SELF_SIGHT); nothing says how frames of his screen are prepared (SELF_SIGHT §6.2).\n\n### 20.6",
        "look closer when you want.\"\n\n**Note to MIND1 (not sent to him, and not part of any line above):** the self-sight sentence is the only sentence about his sight of himself (SELF_SIGHT); nothing he's told says how frames of his screen are prepared (SELF_SIGHT §6.2).\n\n### 20.6",
    ),
    # SHOULD (a): L1 test in item 3 Focus
    (
        "   - `<look>closer</look>` always reads;\n",
        "   - `<look>closer</look>` always reads (a `<look>closer at …</look>` whose words name himself is a self-look, not a read: item 13);\n"
        "   - with a `body` attention target set (a self-look, SELF_SIGHT §5.3), no focus trigger fires over a 60 s scripted scene with a dwelling object in view;\n",
    ),
    # SHOULD (a): L3 and L7 tests as item 13
    (
        "because they move his eyes.\n\n#### 20.8.2 Native and Termux",
        "because they move his eyes.\n"
        "13. **Self-looks (L3, and L7's request to MIND1; `rig2/life/requests/LIVESIGHT_selfsight.md`, SELF_SIGHT §5.1):**\n"
        "   - L3 `words.js`: 200 phrasings, including everyday, slang and colloquial phrasings for every region group, his clothes and his reflection (\"my dick\", \"my ass\", \"my tits\", \"my abs\", \"my tummy\", \"my stomach\", \"my junk\", \"my reflection\", \"my outfit\", \"what I'm wearing\", \"myself\", \"my body\"): every self-phrasing routes to self-sight and makes no `POST /api/livesight/read` and no meter booking; every other `closer` phrasing still reads (spies on the route and the meter);\n"
        "   - `words.js` imports `isSelfLook` from `js/bodylife/selfsight/route.js` (no copied list);\n"
        "   - L1's case (a `body` target, no focus trigger over 60 s) is in item 3;\n"
        "   - L7: the `rtSenses` golden (MIND1's, from §20.5.9) contains the self-sight sentence and no statement about masking, filling or preparing frames (\"mask\", \"censor\", \"blur\", \"covered up for\", \"hidden from you\"). The ban is scoped to that line; garment and occlusion words elsewhere are untouched.\n"
        "\n#### 20.8.2 Native and Termux",
    ),
]

# ---------------------------------------------------------------- ARTICULATION_SPEC
EDITS[S + "/rig2/ARTICULATION_SPEC.md"] = [
    # SHOULD: A13 named
    (
        "parts with the A13 bulge part",
        "parts with the BODY_LIFE_SPEC §6 A13 bulge part",
    ),
    # SHOULD: R5 needs WD0's zoneMaskOf
    (
        "| `render.js`, shaders, `rig2/rig2.json` | R0–R2, the canon cut |",
        "| `render.js`, shaders, `rig2/rig2.json` | R0–R2, the canon cut; WD0's `zoneMaskOf` (WARDROBE_V2 §6.3), which `zoneMask` draws from |",
    ),
    # SHOULD: R6 files gain gaze.js; needs gain R16b
    (
        "`js/mind.js`, `tests/run.sh` | R0–R5; hands slice 1 installed (H29) |",
        "`js/mind.js`, `tests/run.sh`, `js/rig2/gaze.js` (R4's file: the self-target kinds of §5.12) | R0–R5; hands slice 1 installed (H29); R16b's module (`js/bodylife/selfsight/`) behind `selfView`, `frameRec` and `snapshotRec` (SELF_SIGHT §10.1: two R16b builder-days come before R6) |",
    ),
    # SHOULD: x1.5-2.5 rule named
    (
        "on his phone (×1.5–2.5 rule) |",
        "on his phone (BODY_LIFE_SPEC §7's ×1.5–2.5 phone rule) |",
    ),
    # SHOULD (c): R5, R6, R7 tests
    (
        "\n\n**Rules every package keeps** (same as the hands build):",
        "\n\n**Tests for the self-sight additions** (R5, R6, R7; from `rig2/life/requests/ART_R4_R5_R6_R7_selfsight.md`, SELF_SIGHT §10.3):\n"
        "- **R5:** for 500 random states per surface, the frame record's `drawn.parts` equals the parts R5 drew, its crop rows equal the visible body rows within 1 px, and every field self-sight reads is present (schema check against the scene field list); `zoneMask` covers every uncovered explicit-zone pixel of the piece-id pass and nothing outside the 4 px grown mask; under random scroll, zoom and body motion during `hold`, the reported rects, transforms and masks match the captured frame with 0 uncovered zone pixels, and any change during the hold is reported by `release` (SELF_SIGHT §10.3 test 10). SELF_SIGHT §10.3 test 1 (the differential) runs here.\n"
        "- **R6:** `BODY_CALLS` contains `selfView` and `frameRec`; `missingCalls(rig2Body)` is empty. `snapshotRec`'s mask equals the piece-id pass's on-top zone pixels of the same frame; after the art version changes, the stored mask and md5 still describe the stored image. `snapshotRec` has its own browser test, and H10's `snapshot.browser.mjs` stays green unchanged, rig2 on and off (§7.3).\n"
        "- **R6, the gaze test** (the request's R4/R6 test; with R6 only, DECISIONS FS): a `{kind: 'body', landmark: 'navel_C'}` target moves the drawn head down and the eyes down within the caps, with a blink on a head move over 17°; live sight's centre-of-gaze target is empty meanwhile. Under MINOR, targets on the genital, butt and nipple landmarks produce no drawn gaze move toward them (gaze trace) and a `stoppedBy: 'minor'` entry with no landmark.\n"
        "- **R7:** the two bench rows report on his phone.\n"
        "\n**Rules every package keeps** (same as the hands build):",
    ),
    # SHOULD (c): beside the H10 test line
    (
        "`tests/unit/hands/body_phone.test.mjs` and `snapshot.browser.mjs`, plus the body suite.\n",
        "`tests/unit/hands/body_phone.test.mjs` and `snapshot.browser.mjs`, plus the body suite. Self-sight doesn't change `snapshot.browser.mjs`; `snapshotRec(maxW)` has its own browser test (§7.2, tests for the self-sight additions).\n",
    ),
    # SHOULD: §12.12 lands with R6
    (
        "which self-sight reads (SELF_SIGHT §5.4).",
        "which self-sight reads (SELF_SIGHT §5.4) (at R6, with §5.12 \"Attention on himself\"; R4 unchanged, DECISIONS FS).",
    ),
]

# ---------------------------------------------------------------- WARDROBE_V2
EDITS[S + "/canon/WARDROBE_V2.md"] = [
    (
        "- **Parity:** the JS and Python sides agree on 2,000 states and posts (the combination test's step 1 corpus), including `drawable`.\n",
        "- **Parity:** the JS and Python sides agree on 2,000 states and posts (the combination test's step 1 corpus), including `drawable`. The self-sight exports of §6.3 are in it too: `zoneMaskOf`, `topOf`, `bulgeOf` and each window's `region` exist, are pure, and give the same answers in JS and Python on the same 2,000-state corpus; `zoneMaskOf`'s pixels equal the registered mask's (md5). The combination test's explicit-zone check (§4.2) imports `zoneMaskOf` (no copied mask) once WD0 exports it.\n",
    ),
]

# ---------------------------------------------------------------- PLAN_slice2
EDITS[S + "/hands_build/PLAN_slice2.md"] = [
    (
        "| Time | About 33 to 38 builder days; about 18 to 22 days end to end with two lanes (section 5) |",
        "| Time | About 34.5 to 39.5 builder days, 1.5 of them for his body in his screen's frames (E2); about 18 to 22 days end to end with two lanes, at most 1.5 more with that work (section 5) |",
    ),
    (
        "### E2. His eyes (3 days, plus qualification)\n",
        "### E2. His eyes (3 days, plus qualification; about 1.5 more for his body in his screen's frames, below)\n",
    ),
    (
        "About 1.5 builder-days across E2, N2's matching and the app's capture and fill (SS\n  §10.1).\n",
        "About 1.5 builder-days across E2, N2's matching and the app's capture and fill (SS\n  §10.1), counted in E2's heading and in §5.\n",
    ),
    (
        "| E2 his eyes | 3 |\n",
        "| E2 his eyes | 3 |\n| E2 his body in his screen's frames (with N2's matching and the app's capture and fill; SELF_SIGHT §10.1) | 1.5 |\n",
    ),
    (
        "| **Total** | **about 36 to 38** (33 if N2 lands at the low end and E1 reuses slice 1's word checks as planned) |",
        "| **Total** | **about 37.5 to 39.5** (34.5 if N2 lands at the low end and E1 reuses slice 1's word checks as planned) |",
    ),
    (
        "about **18 to 22 days end to end**.\n",
        "about **18 to 22 days end to end**. The 1.5 days for\nhis body in his screen's frames are split between the two lanes, so they add at most 1.5 days to that.\n",
    ),
]

# ---------------------------------------------------------------- DELTAS_SELFSIGHT
EDITS[S + "/rig2/amend/DELTAS_SELFSIGHT.md"] = [
    (
        "For DECISIONS FH (the owner: he sees his own nude body) and FS",
        "For DECISIONS FH (the owner's request that he see his own nude body) and FS",
    ),
    (
        "`rig2/ARTICULATION_SPEC.md` §0, §3.4 test F5, §5.2, §5.12, §7.2 (R5, R6, R7),\n  §7.3, §12.12; `rig2/LIVE_SIGHT_SPEC.md` §20.2.2, §20.5.9, §20.7 (L1, L3, L6); `hands_build/PLAN_slice2.md` N1, N2,\n  E1, E2; the new request",
        "`rig2/ARTICULATION_SPEC.md` §0, §3.4 test F5, §5.2, §5.12, §7.2 (R5, R6, R7, and\n  their tests), §7.3, §12.12; `rig2/LIVE_SIGHT_SPEC.md` §20.2.2, §20.5.9, §20.7 (L1, L3, L6), §20.8.1 (items 3 and 13);\n  `hands_build/PLAN_slice2.md` §0, N1, N2, E1, E2, §5; the new request",
    ),
    (
        "on his phone (×1.5–2.5 rule). | ART item 5 (R7 row) |",
        "on his phone (BODY_LIFE_SPEC §7's ×1.5–2.5 phone rule). | ART item 5 (R7 row) |",
    ),
    (
        "| SS §10.1 | [later], with each package |",
        "| ART_R4_R5_R6_R7_selfsight item 5; BL_selfsight items 9, 10, 11; MAKER_selfsight items 4, 7, 9; HS2_E2_selfsight items 3, 4; MIND1_selfsight items 1–3; LIVESIGHT_selfsight item 1; SS §10.1 | [later], with each package |",
    ),
    (
        "goes to the body, not to `/api/livesight/read` (until R16b's `selfView` exists the body answers with nothing); `gazeNow()` reports that self-target's `kind`. | LIVESIGHT items 1, 2; ART item 7; §20.7 L6 row |",
        "goes to the body, except under MINOR, when a self-look aimed at an explicit-zone landmark (genitals, butt) or a nipple sets no target, moves no drawn gaze and is logged `stoppedBy: 'minor'` with no region named (SELF_SIGHT §5.1, §7; ARTICULATION_SPEC §5.12); no self-look goes to `/api/livesight/read` (until R16b's `selfView` exists the body answers with nothing); `gazeNow()` reports that self-target's `kind`. | LIVESIGHT items 1, 2; ART items 4 (the MINOR rule), 7; §20.7 L6 row |",
    ),
    (
        "with A2's stamping and A4's touch polygons",
        "with A2's stamping and BODY_LIFE_SPEC §6 A4's touch polygons",
    ),
]

# ---------------------------------------------------------------- H_selfsight_slice1
EDITS[S + "/hands_build/requests/H_selfsight_slice1.md"] = [
    (
        "for DECISIONS FH (the owner: he sees his own nude body) and FS",
        "for DECISIONS FH (the owner's request that he see his own nude body) and FS",
    ),
]


def main():
    plan = {}
    ok = True
    for path, edits in EDITS.items():
        with open(path, encoding="utf-8") as f:
            text = f.read()
        for old, new in edits:
            n = text.count(old)
            if n != 1:
                print(f"FAIL {path}: anchor found {n} times: {old[:80]!r}")
                ok = False
                continue
            text = text.replace(old, new, 1)
        plan[path] = text
    if not ok:
        print("nothing written")
        return 1
    for path, text in plan.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print("written", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
