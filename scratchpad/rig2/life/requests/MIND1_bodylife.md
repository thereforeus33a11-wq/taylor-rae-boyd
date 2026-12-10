# Request to MIND1 (js/mind.js, self.js, life.js, feel.js, people.js, eyes.js): his body and the things he makes, in his mind

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md` §3.16, §8.3 "The mind" items 1–10) and the
maker lane (MK = `rig2/life/MAKER_SPEC.md` §7, MIND1 row). BUILD_ORDER tier 0 row 20; DECISIONS FG.
MIND1 owns these files, so everything here is a request; nothing in BL or MK edits them.

Order (BUILD_ORDER lead item L10): H20 (slice 1's `mind.js` package) → MIND1's depth pass → these. Item 10 is the one R13
and R16 need first; please take it as early as the file lock allows. `js/life.js` keeps its name and place; the body's
code lives in `js/bodylife/` (DECISIONS FG), so the two never share a folder.

## Body (BL §8.3 items 1–10)

1. **`<plan>` in `TAG_NAMES`** (via H20 if it is still open; `S/hands_build/requests/H20_bodylife_plan_tag.md` asks
   for it there). Never spoken or captioned; the text goes to the body's `plan(op)` (BL §4.5, §8.2). If H20 merged
   without it, add it here, exactly as that file says.
2. **The `[Your body: …]` block**, spliced after IN YOU, **in the live input only, never in history** (as SPEC_DEPTH A5
   places IN YOU), and left out when nothing changed and nothing happened. Format: BL §3.16.3: one pose line (≤ 160
   characters, BL §3.16.1) with up to 3 efference items, then 0–4 felt-fact lines, oldest first, extra ones merged.
   The body builds the text; the mind places it.
3. **`Life.stir` calls from felt facts** (BL §3.16.5), under SPEC_DEPTH A2's saturation rules, with MINOR passed:
   pleasant → glow +0.1–0.3; turned on (adult owner) → want +0.1–0.3; ticklish → spark +0.2 and a laugh;
   sore → hot +0.2–0.4 or uneasy +0.2; repeated jabs → hot +0.3; dropped → uneasy +0.3, hot +0.2; carried gently → none.
   Under MINOR there is no want stir.
4. **Body states readable in IN YOU as body words**: "sore", "dizzy", "sweaty", "jumpy", "groggy" (BL §3.14,
   §3.16.5). No arousal word anywhere under MINOR.
5. **A `body:` hand in self.js**: `body: numbers` (the full applied table for the channels he names), `body: where am I`
   (place, posture, facing), `body: where's my phone` (held things). Read only (BL §3.16.1).
6. **people.js: who touched him how**, as his own marks only (episodes and body events logged like other events:
   where, who, how it felt), so he can bring them up later and his preferences learn (BL §3.16.5).
7. **life.js: a read API for idle rates and the `chills` trigger**: `Life.felt(now)` as it is (families, boredom,
   attention, whim, fatigue, lust) read by the idle scheduler every second (BL §4.7); and a `chills` event when one
   feeling family rises ≥ 0.4 within 5 s (BL §3.14; music he hears counts through the same feelings).
8. **`<feel>` in the want family reaching `arousalBody`**, through the body-state store's API (`controller.stimulus`
   with `src: 'mind'`), under MINOR rules (BL §3.15: his own sexual thoughts are one of the things that raise it; under
   MINOR it can't rise).
9. **The sleep `wake` path takes a cause**, so the fact names it: "[A jab in your ribs woke you.]" (BL §3.12.4).
10. **`mind.minorNow(now)`**: a per-frame MINOR read with no text argument: the last heard text's `_kidMinor` result,
    latched, OR `people.hereMinor()` OR `kidAway(now)`. The body applies the same one predicate as SPEC_DEPTH A3
    (BL §1.5) once per frame and stamps it on every stimulus.

## Maker (MK §7, MIND1 row)

11. **WHAT YOUR HANDS CAN DO** lists `dress: outfit NAME`, `dress: wash ITEM`, `makeup:`.
12. **YOUR PHONE** names the sewing table, rack and upkeep page, and anything drying or in progress.
13. **ON YOU** names made items, alterations and wear ("your mesh top, a small rip at the hem", MK §3.11).
14. **The `make` itch** counts `tailor/` and `upkeep/` pages as it counts workshop pages.

## Tests that show it's done

- Parser: `<plan>` never spoken or captioned, passed to the body once (item 1).
- Prompt build: the body block sits right after IN YOU in the live input and is absent from every history entry; absent
  when the body reports nothing (item 2).
- `Life.stir`: each felt quality moves the listed family within its range; under MINOR no want stir and no arousal
  word in IN YOU, the body block or the pose line (items 3, 4, 8). A property test over 500 random felt-fact sequences,
  half under MINOR.
- `body:` hand: each of the three asks answers from a stub body record, read only (item 5).
- people.js: an episode lands as his own mark with who, where and how it felt (item 6).
- life.js: `chills` fires on a 0.45 rise inside 5 s and not on a 0.3 rise or a slow 0.45 (item 7).
- `wake`: a stub jab wakes him and the fact names the jab (item 9).
- `minorNow`: true for each of its three sources alone, false with none; latched across frames until the next heard
  text changes it (item 10).
- Maker lines: with a stub made table, WHAT YOUR HANDS CAN DO, YOUR PHONE and ON YOU carry the lines; the `make` itch
  counts a `tailor/` step (items 11–14).

## When it can land

- Item 10 first, as soon as `mind.js` is free after H20 and the depth pass (R13 and R16 read it; BUILD_ORDER rows 9
  and 35, so before about d15).
- Items 1–9 before R16 (about d15–25).
- Items 11–14 with M4/M5 (about d11–30), after H29.
