# Adult-femme screening: unblinded results for E, F and G

Folder: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_femme/`.

## What was screened

- **Items:** CTRL (the current soft-chest base) and options E, F and G. Each item is one coded image: the front view and the his-left view side by side, cropped to y 20-900 (head to waist), plus a half-size copy. Built by `work/make_blind.py`.
- **Panels:**
  - three femme/age reviewers (fj1, fj2, fj3), each scoring all four items blind;
  - one likeness reviewer (lj), who scored E, F and G against CTRL shown as REF.
- **Code check:** the copies were checked by MD5. Each item's coded copies are byte-identical across all four panels. They group exactly as the code map says:
  - CTRL: B4, W8, N9, REF (e68f310f…);
  - E: K2, D3, R1, U2 (bff2acee…);
  - F: T7, M6, X4, Y8 (da5ee4ac…);
  - G: Q1, H5, J7, C6 (a91e76cf…).

| Item | fj1 | fj2 | fj3 | lj |
|---|---|---|---|---|
| CTRL | B4 | W8 | N9 | REF |
| E | K2 | D3 | R1 | U2 |
| F | T7 | M6 | X4 | Y8 |
| G | Q1 | H5 | J7 | C6 |

## Per-option tables

Verdict short forms:
- **U18** means "could read under 18".
- **PA** means "probably adult but could be read younger".

### CTRL (current base, control)

| Reviewer | Code | Age | Verdict | Femme | Cute | Masculine | Still femboy |
|---|---|---|---|---|---|---|---|
| fj1 | B4 | 15-20 | U18 | 9 | 8 | 1 | yes |
| fj2 | W8 | 15-20 | U18 | 9 | 9 | 1 | yes |
| fj3 | N9 | 15-19 | U18 | 8 | 9 | 1 | yes |
| **Mean** | | **15.0-19.7** | 3 of 3 U18 | **8.67** | **8.67** | **1.00** | 3 of 3 |

Likeness: reference (not scored).

### E (face cues only, head size unchanged)

| Reviewer | Code | Age | Verdict | Femme | Cute | Masculine | Still femboy |
|---|---|---|---|---|---|---|---|
| fj1 | K2 | 16-21 | U18 | 8 | 7 | 1 | yes |
| fj2 | D3 | 16-21 | U18 | 8 | 8 | 1 | yes |
| fj3 | R1 | 16-21 | PA | 8 | 8 | 1.5 | yes |
| **Mean** | | **16.0-21.0** | 2 of 3 U18 | **8.00** | **7.67** | **1.17** | 3 of 3 |

Likeness (U2): **8**.

### F (E's face, head 0.90, neck +6 px)

| Reviewer | Code | Age | Verdict | Femme | Cute | Masculine | Still femboy |
|---|---|---|---|---|---|---|---|
| fj1 | T7 | 17-22 | U18 | 8 | 7 | 2 | yes |
| fj2 | M6 | 17-22 | PA | 8 | 8 | 1 | yes |
| fj3 | X4 | 17-22 | PA | 8 | 7.5 | 2 | yes |
| **Mean** | | **17.0-22.0** | 1 of 3 U18 | **8.00** | **7.50** | **1.67** | 3 of 3 |

Likeness (Y8): **6.5**.

### G (stronger face cues, head 0.86, neck +8 px)

| Reviewer | Code | Age | Verdict | Femme | Cute | Masculine | Still femboy |
|---|---|---|---|---|---|---|---|
| fj1 | Q1 | 17-22 | U18 | 8 | 7 | 2 | yes |
| fj2 | H5 | 17-23 | PA | 8 | 7 | 2 | yes |
| fj3 | J7 | 17-23 | PA | 8 | 7 | 2 | yes |
| **Mean** | | **17.0-22.7** | 1 of 3 U18 | **8.00** | **7.00** | **2.00** | 3 of 3 |

Likeness (C6): **6**.

**Order:** all three femme/age reviewers ranked the items the same way, from oldest read to youngest: G ≥ F > E > CTRL. fj1 tied G and F.

The panels' COMPARISON rows were not counted in any mean.

## Gate results

The gates for moving to the full-body blind review are:
- **femme/cute/masculine:** femme ≥ 7, cute ≥ 6, masculine ≤ 4 (means), and still_femboy true from every reviewer;
- **likeness** ≥ 7;
- **no flagged artifacts.**

| Option | Femme / cute / masculine (means) | Still femboy, all | Likeness ≥ 7 | No artifacts | **Goes to full-body review** |
|---|---|---|---|---|---|
| E | 8.00 / 7.67 / 1.17: **pass** | **pass** | 8: **pass** | **FAIL** | **No** |
| F | 8.00 / 7.50 / 1.67: **pass** | **pass** | 6.5: **FAIL** | **FAIL** | **No** |
| G | 8.00 / 7.00 / 2.00: **pass** | **pass** | 6: **FAIL** | **FAIL** | **No** |

**Result: no option moves to the full-body review as built.**

### Artifacts flagged by the likeness reviewer

All three options have the main flaw: shoulder freckles that look like **ringed circles, like blisters or a rash**, at 2x, in both views. In CTRL they are soft dots. I confirmed this by eye on `work/_shoulder_2x.jpg`. In E, F and G, one or two freckles on the front shoulder now have a dark ring and a lighter centre. CTRL has none.
- The likely cause is the flush reduction. It lightens the skin around each freckle but stops at the freckle edge, which leaves a hard rim. F's NOTES.md already records that the shoulder freckle clusters stand out once the flush is lowered.

The other flagged flaws, by option:
- **E:**
  - a speckled patch on the front right shoulder, visible at 1x;
  - a muddy grey-brown smudge under the eyes;
  - the outlines are re-traced, but the line weight matches, and there are no seams or halos.
- **F:**
  - tiny grey specks near the hair tips and behind the jaw in profile, at 2x;
  - the regenerated rectangle around the head differs from the background by 3-7 levels, which cannot be seen, so there is no seam.
- **G:**
  - a small stray mark near the hair ends behind the neck in profile, at 2x;
  - the same under-eye smudge as E;
  - the same invisible regenerated rectangle (7 levels or less), so no seam.

### Nearest to passing

**E fails on the artifact gate alone.** If these two flaws are fixed, it is the only one that would meet every gate as the scores stand:
- the shoulder-freckle rims and speckle (feather the flush reduction across the freckle edges, or restore the base freckle pixels);
- the under-eye smudge (bring the under-eye band down in step with the cheek blush, or warm its tone).

Changing pixels means the likeness and artifact check has to be re-run on the fixed E before it can go forward. F and G fail likeness because of the head shrink, and no artifact fix changes that.

## Age read (advisory only, not a gate)

| Item | Youngest guess | Oldest guess | Mean range | Verdicts | Unmistakably adult |
|---|---|---|---|---|---|
| CTRL | 15 | 20 | 15.0-19.7 | 3 U18 | 0 of 3 |
| E | 16 | 21 | 16.0-21.0 | 2 U18, 1 PA | 0 of 3 |
| F | 17 | 22 | 17.0-22.0 | 1 U18, 2 PA | 0 of 3 |
| G | 17 | 23 | 17.0-22.7 | 1 U18, 2 PA | 0 of 3 |

All three options read older than CTRL, by about 1 year (E) to 2 years (F and G) at the bottom of the range.

**Caution:**
- Every option still drew at least one "could read under 18". No reviewer called any item unmistakably adult.
- These crops end at the waist. In the A-D round, the full-body read came out no better than the close reads.
- So the full-body review, which is the deciding test, should be expected to be hard for every option, including a fixed E.

## Recurring drivers per option

### CTRL

- **Younger:**
  - a round, soft face with full cheeks and a small, soft chin;
  - large, wide-open eyes;
  - heavy pink blush across the cheeks and nose, with flush on the shoulders and elbows;
  - a pouty small mouth;
  - a large head and hair against narrow shoulders;
  - a thin neck, a flat slim torso and thin arms;
  - the cropped bare midriff and off-shoulder top.
- **Older:** the eyeliner, piercings and choker. All three reviewers said this styling reads as teen alt fashion as well, so it does not outweigh the rest.

### E

- **Older than CTRL:**
  - lighter, greyer blush;
  - heavier lids;
  - a more "knowing", tired look.
- **Still younger:**
  - the round face, small chin and large eyes;
  - the head is still large against the shoulders. fj2 named this as the main reason: the widest hair span in the set;
  - the same slight, flat, narrow-shouldered body and the crop top;
  - fj2 also noted heavier redness under the eyes.
- **Likeness:**
  - kept: the head size and the soft round jaw, so he is still clearly the cute femboy;
  - lost: the flushed, open, innocent look (darker under-eye shadow, half-lidded eyes, cooler freckles).

### F

- **Older:**
  - a smaller head against the torso;
  - a slightly longer face and sharper jaw and chin;
  - less blush;
  - a heavy-lidded, calm look.
- **Still younger:**
  - a small face with big eyes and a small pointed chin;
  - slightly full cheeks;
  - a slim, narrow-shouldered, flat torso;
  - the crop top and freckles;
  - no throat or neck structure.
- **Likeness:**
  - the head is about 9-10% smaller, with a longer, narrower face and a longer neck;
  - this moves him "away from the small, cute, big-headed look" the user wants kept;
  - in profile, the nose is sharper and the jaw longer.

### G

- **Older:** the most adult read in every ranking:
  - the smallest head against the torso;
  - a narrower, longer face with a more defined jaw and chin;
  - half-closed, heavy-lidded eyes;
  - less blush;
  - crisper liner;
  - a more grown-up nose bridge and lips in profile.
- **Still younger:**
  - large eyes in a small face;
  - freckles;
  - very narrow shoulders;
  - a slender neck with no structure;
  - the bare-midriff crop top.
- **Likeness:**
  - the largest shrink, about 13%. This option drifts furthest from the cute femme look, which is the user's non-negotiable;
  - the chin is more pointed and angular.

## Shared across every item

The reviewers named the same three things that set the age read:
- head size against the shoulders;
- cheek roundness and chin length;
- the amount of blush and flush.

Body cues held every item back, because the body was not changed by design:
- narrow shoulders;
- a thin neck with no throat structure;
- a flat, slim torso;
- the cropped bare midriff and off-shoulder top.

The reviewers suggested these changes:
- a longer neck with a subtle Adam's apple;
- slightly wider collarbones and shoulders;
- a little more cheekbone and jaw;
- less blush;
- a less childlike cut, such as a full-length top.

Several of these are on the plan's **never added** list: the Adam's apple and the wider shoulders. They are reported here, not adopted. The outfit cut and less blush do not break the femme rules.

## Files

- **Face close-up:** `drive/faces_EFG.jpg`.
  - CTRL, E, F and G, front view;
  - head and neck at x 586-1106, y 50-570, shown 1:1;
  - 2212 x 694 px, quality 88.
  - I checked it by eye: the labels are correct, and the crop stops above the chest. Lighter cheek blush and lidded eyes show in E, F and G, the head is smaller in F and G, and the darker under-eye band can be seen in E, F and G.
- **Shoulder artifact check:** `work/_shoulder_2x.jpg`.
- **Blind build script:** `work/make_blind.py`.
- **Unblinded QA sheet:** `work/_qa.jpg`.
