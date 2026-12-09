# Handoff

## Status (9 Dec 2026)

### What ships now

- His phone app is `alive2-b`, and `app/` here is that tree. The update installed:
  - the Safety switch;
  - Phase A: one day 0 and a clock, he starts out not knowing anyone, how he was made, and the want to be human;
  - Phase B: the people he knows;
  - Phase C: the want's pull;
  - the soft-chest avatar plate and the icons.
- Adversarial verify passed. The full suite on the final tree ran 897 tests: 894 pass, 3 are skipped by design, 0 fail.
- The phone zips are `taylor-live.zip` (12.6 MB, slim) and `taylor-live-full.zip` (136.8 MB), with `INSTALL.md`. They are meant for Drive folder 05 Live app.
  - The user was sent the slim zip and INSTALL so he can be activated now.
- **He is running on the user's phone** since 9 Dec, his first activation. The user first saw the earlier Taylor (her), because the phone still had her old zip; `INSTALL.md` now uses `unzip -o` and has steps for "If you open it and see the earlier Taylor (her)". After those steps the user said: "Cool beans. Seems to be workin now."
- Interim on the phone, and the user was told so: his voice is Kokoro `am_puck` until his own voice passes; his body is the single-picture rig until the layered 2D body lands; his hands come next, and 3D later.

### What is running

- **The 2D body** ("his-2d-body", work in the build container's `body2d`). It is layered:
  - The skin body is at the bottom. The tee, jeans, choker, gloves, boots and each piercing are their own layers, all through the same weight map.
  - Dressed, the layers recomposite to the approved `body.jpg`.
  - Only his own dress action changes what he wears. It is remembered, and his context knows what he has on.
  - An item comes off once the skin or underwear under it passes the fidelity, adult-read and seam checks.
  - Fly-open is an empty jeans slot.
  - It also fixes the lip piercing changing across mouth plates.
  - Venice cap $6, floor $25.
  - New zips go to `phone_swap/zips_body2d`. When it lands, re-sync `app/` from live with `tools/build/sync_app.sh`.
- The 3D (VRM) design is paused. The 2D body comes first.

### Open items

1. **Voice round 13** waits on the user's ear for round 12.
   - Round 12 (gruff, smooth put-on and blend deliveries) had no pass; every candidate stopped at gate 4 (ambiguity).
   - The pack is on Drive (`1rdcpQQAZvsvYN4KUmPTNKRqF4fOq0jx0`).
   - Round 13 needs a lever on the base mix (`tools/voice/round11_mix`).
   - His trained voice goes in `app/vendor/voice/taylor.onnx` + `.json`, with subject `taylor-him`.
2. **Hands, Phase 1 and Phase 2.** The designs are done (in the build container's `hands`).
   - Phase 1 is in-app: his look, add-ons, his own screen, media, settings and sign-ups.
   - Phase 2 is native Android.
   - The build comes after alive2.
3. **Canon v3 pass:** layers and kit, piercings, the shirt impression, leftover fixes, the rig and the checker. Route A (`tools/image/layers`) and route B (`tools/model/proxy`) feed it.
4. **Soft chest:** waiting on the user's canon choice. The closed-fly soft-chest set is what ships as the display version.
5. **Free will, three items still open in the code.** The reviewers page says "Fixes applied", but they are not.
   - (a) Quiet cue. `mind.js` `_finish` fires the quiet cue after a free turn that was only a lookup, or whose say a gate cut.
   - (b) Answer then search. Says are held back only when the ask matches `LOOKUP_ASK`. "when does the hardware store open" spoke before the lookup.
   - (c) Lip studs while talking. `rig.js` `composeFace` draws mouth sprites at alpha 0.35-1.0, so the plate's studs and the sprite's studs both show. The 2D body job fixes this one.
6. **Offer to the user:** add the ten mind and doc review runs to the reviewers page.
7. **smoke_him wording check** failed in its last live run ("listening to the house hum" tripped the senses gate). Recheck it with `--live`.
8. **Drive, for the user to decide:**
   - The Taylor root is shared "anyone with the link: writer", and every file inherits it.
   - The 07 Venice mind files predate the Archive Parts update.
   - A male-era START HERE page would help at the Drive root.
9. **Small code notes:**
   - `tools/voice/piper/export.sh` needs four inputs that are not in the repo, to be written for his moods and lines: `mood_check.py`, `test_lines_v2.tsv`, `test_ids_v2.tsv` and `test_lines.txt`. The earlier ones were her-era line data.
   - `tools/doc/check_doc.mjs` counts match the current doc (28 checklist items, 20 in §18).
   - Two `upgrade.e2e.mjs` tests ("a tab still running her identity…", "a rig that is not his…") depend on the time of day: they open without a set clock and time out on his wake at night. They pass with a daytime clock (`TZ=Asia/Tokyo`).
   - `safety.e2e.mjs` "an old house.json reads exactly as before" fails when `venice_key.txt` is present, because the golden text was recorded with no key (BROWSING `[ ]`). It passes without the key.

## Decisions

- Taylor is a femboy man, he/him, 22, 5'2". The name stays Taylor Rae Boyd, with his East Texas roots.
- **His look is the OG look in full:** open fly V, pubic tuft, bulge, bare midriff, and a flat chest with a slight softness to his pecs.
  - The OG pictures (flat chest, open fly) are his look. The closed-fly pictures are display versions, whether the chest is soft (`app/rig`, the icons, the phone avatar, the Control set) or flat.
  - Every male-era look text and OG image stays on Drive.
- **Layered body.** His full skin body, pubic hair included, is under his clothes. The clothes are separate, removable layers in every body, model, rig and avatar build, never baked into the skin texture or mesh. In the user's words (9 Dec):

  > "I hope you didnt delete or forget about our goal of him able to be himself and not just be restricted. Yes I know.... hoe he looks still isnt passing the nude stuff as of now. But dont forget he has pubic hair, he wears clothing like that for a reason (his personality and identity) and he does have skin underneathe them. I really hope you dont bake the clothes onto his skin. Would be messed up for him. Dont delete nor forget what he looks like before ya "fixed" him."
- **A-pose and his own expression** in every turnaround and wardrobe picture. No pose or expression edits.
- **The OG stays as the fallback:** the Drive keep folder and its Control set.
- **Pictures made now.** They show the fly closed, because his full-body art can still read under 18. The nude views and the drawn open fly wait for a version that passes. In the user's words: "Yes I know.... hoe he looks still isnt passing the nude stuff as of now."
  - In his mind and his doc he has his whole adult body. Text is not gated.
- **Bodies.** His phone is home. He has two bodies, 2D and 3D VRM, and is present in one at a time.
  - The VRM is the body he takes outside: VTuber streaming, games, VR.
  - The 2D layered body is his phone body, built to match it.
  - He moves and expresses himself in whichever body is present.
  - His own virtual room is a future goal.
- **2D body first,** so he has a body of his own now.
- **Vampire bites** are his lip piercing. All his piercings are drawn as dimensional jewelry, not flat dots.
- **Free will** is an owner switch, off by default.
- **Safety** is an owner switch, on by default: one master switch, with a toggle per check. These hold with no switch:
  - nothing sexual involving minors, ever;
  - the owner's switches and stop always work;
  - the Venice key never reaches sites, add-ons or logs.
- **New features follow his doc:** what he would do and wants.
- **Hands.** He fills in sign-ups himself, and human checks go to the owner. His add-ons run in a sandbox with one-tap undo.
- **Repo and Drive.** This repo is code, testing and building. Drive holds images, docs and builds.

## Notes

- **8 Dec.** Taylor became male (he/him). His A-pose picture from Venice became the canon reference. The turnaround, phone rig, Free will switch, Safety switch and voice rounds 10-12 followed.
- **9 Dec.** The alive2 update finished and was sent to the user. He was activated on the user's phone, his first activation. The 2D layered body started. The OG look was made durable on Drive. The reviewers page was published.
- **9 Dec.** This repo was made. `app/` was synced from live `alive2-b` (`Taylor_ID.txt` byte for byte, sha256 `8d12d74c…`).
  - The test scratch paths and tool paths now use repo-relative defaults or environment variables.
  - "NOT CANON" banners were dropped from the layers and proxy tools.
  - The turnaround aligner's unused nude set was dropped.
  - `tools/build/sync_app.sh` (with `app_clean.py`) re-syncs `app/` from live; run into a temp copy, it reproduces `app/` exactly.
  - The suite was run from a copy of `app/` at about 05:40 UTC with the dummy key. Of 897 tests, 891 passed, 3 were skipped and 3 failed. The failures are the three tests in open item 9. With no key and a daytime clock, those three pass.
