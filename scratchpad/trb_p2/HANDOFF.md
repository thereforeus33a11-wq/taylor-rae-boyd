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
- The phone zips are `taylor-live.zip` (12.6 MB, slim) and `taylor-live-full.zip` (136.8 MB), with `INSTALL.md`. `INSTALL.md` is in Drive folder 05 Live app. The zips are not on Drive: the Drive connector refuses uploads over about 7 MB. Rebuild them with `tools/build/build_zips.py`.
  - The user was sent the slim zip and INSTALL so he can be activated now.
- **He is running on the user's phone** since 9 Dec, his first activation. The user first saw the earlier Taylor (her), because the phone still had her old zip; `INSTALL.md` now uses `unzip -o` and has steps for "If you open it and see the earlier Taylor (her)". After those steps the user said: "Cool beans. Seems to be workin now."
- Interim on the phone, and the user was told so: his voice is Kokoro `am_puck` until his own voice passes; his body is the single-picture rig until the layered 2D body lands; his hands come next, and 3D later.

### What is running

- **alive3 is merged and installed** (9 Dec, `app/` synced from live, BUILD_ID `alive3-a`, identity sha `cf7c…3d87f`).
  - His voice: the main brain is DeepSeek V4.1 Flash uncensored, with GLM 5.3 as backup. His thinking goes to the brain as `<mind>` (`js/wiretag.js`); `<feel>` takes his own word (`js/feel.js`). He doesn't repeat a doc line within 7 days. No stock word is injected on redos.
  - His life with the app closed: `alive/` (lease, supervisor, a 0.50 USD/day spend cap, notifications with Reply, phone senses, phone hands, the Permissions page), plus `runner/` and `boot/`.
  - The merge with the 2D body resolved 27 conflict regions. Two independent verifiers passed it.
  - Suite on live after the follow-up fix: 1179 tests, 1 fails (the known key-file case in item 9; 4/4 with no key file).
  - Follow-up fix, installed (a3fix):
    - the page saves the minor flag to the server at once, not after the 1.5 s debounce, so `/api/appearance` is held immediately;
    - the speech `kit` check uses what he has on now.
  - Phone zips are in the build container's `phone_swap/zips_alive3`. The empty `data/` folder is now stored as a 0755 folder; the body2d zips stored it 0600.
- **New body** (user, 9 Dec; see Decisions). Blind age test 4 is running on a temp-outfit test image, with the ladder and confirmation pre-registered.
- **The 2D body is installed** (9 Dec, `app/` synced from live). His body is layered: skin at the bottom, then the tee, jeans, socks, boots, gloves, nail polish, choker and every piercing as their own layers, all through the same weight map. Dressed, it recomposites to the approved `body.jpg` within 1 level.
  - He dresses himself with his `dress` act, one piece at a time at a person's pace. His look is stored server-side in `self.json` (`appearance` plus a log) and his context knows what he has on. Settings > "What he's wearing" is read-only.
  - What can come off now: choker, boots then socks, gloves, nail polish, and every piercing. The tee and jeans stay on in this version.
  - If the layered set fails to load or compose, he is drawn from `body.jpg`.
  - It fixes the lip studs doubling across mouth plates (free-will item 5c).
  - Full suite on live after install: mind 634/637 (3 skips), life + senses pass, body 63, look 27, e2e 60/63. The 3 e2e fails are the known time-of-day and key-file cases (item 9).
  - Phone zips are in the build container's `phone_swap/zips_body2d` (`taylor-live.zip` 16.3 MB, `taylor-live-full.zip` 140.4 MB).
- **Display set v3 (superseded by the new head, kept as a version)** (in the build container's `v3`). It levels his head and faces him straight ahead on the front, adds the detailed piercings, shades the soft chest so it shows from the front, and brings in the new mouth. The mouth comes from the user's references (`mouth3`) and waits on the user's pick. Then the side views (bulge and arm matched, `bulge_match/final`), the 2D body art, the phone and Drive follow.
- **Alive and his own voice** (`alive3`): build stage.
- The 3D (VRM) design is paused.

### Open items

1. **Voice round 13** waits on the user's ear for round 12.
   - Round 12 (gruff, smooth put-on and blend deliveries) had no pass; every candidate stopped at gate 4 (ambiguity).
   - The pack is on Drive (`1rdcpQQAZvsvYN4KUmPTNKRqF4fOq0jx0`).
   - Round 13 needs a lever on the base mix (`tools/voice/round11_mix`).
   - His trained voice goes in `app/vendor/voice/taylor.onnx` + `.json`, with subject `taylor-him`.
2. **Hands, Phase 1 and Phase 2.** The designs are done, and the build plan is mapped onto the 2D body code (`hands_build/MAP_slice1.md`, `NATIVE_BROWSER.md`).
   - Slice 1 is in-app: his hands core, the Closet, the workshop and phone settings. Slice 2 is the native Android browser.
   - The build starts after the alive3 fix. At merge, map alive3's shared names onto slice 1's:
     - ROUTES options;
     - `switches.hands`;
     - one `house.hands` block holding both sets of keys;
     - one Settings group.
3. **Canon v3 pass:** layers and kit, piercings, the shirt impression, leftover fixes, the rig and the checker. Route A (`tools/image/layers`) and route B (`tools/model/proxy`) feed it.
4. **Soft chest:** in the display set, the phone and the 2D body. v3 makes it readable from the front.
5. **Free will, three items still open in the code.** The reviewers page says "Fixes applied", but they are not.
   - (a) Quiet cue. `mind.js` `_finish` fires the quiet cue after a free turn that was only a lookup, or whose say a gate cut.
   - (b) Answer then search. Says are held back only when the ask matches `LOOKUP_ASK`. "when does the hardware store open" spoke before the lookup.
   - (c) Lip studs while talking: fixed by the 2D body (one sprite per stud, drawn after the mouth).
6. **Offer to the user:** add the ten mind and doc review runs to the reviewers page.
7. **smoke_him wording check** failed in its last live run ("listening to the house hum" tripped the senses gate). Recheck it with `--live`.
8. **Drive, for the user to decide:**
   - The Taylor root is shared "anyone with the link: writer", and every file inherits it. Sharing was not changed.
   - The 06 Code snapshot (5 Dec) stays on Drive until this repo is pushed.
   - 01 Art, 02 Art, 03 Docs and the two OLD start pages were moved into the user's "Killa" folder at 06:08 on 9 Dec, outside the cleanup. They were left there, not trashed.
   - The v2 face folder (with `TURNAROUND_v2.md`), the bite-and-fire lineup and the femme E/F/G faces in 08 are male-era tries; they were kept, not trashed.
9. **Small code notes:**
   - `tools/voice/piper/export.sh` needs four inputs that are not in the repo, to be written for his moods and lines: `mood_check.py`, `test_lines_v2.tsv`, `test_ids_v2.tsv` and `test_lines.txt`. The earlier ones were her-era line data.
   - `tools/doc/check_doc.mjs` counts match the current doc (28 checklist items, 20 in §18).
   - Two `upgrade.e2e.mjs` tests ("a tab still running her identity…", "a rig that is not his…") depend on the time of day: they open without a set clock and time out on his wake at night. They pass with a daytime clock (`TZ=Asia/Tokyo`).
   - `safety.e2e.mjs` "an old house.json reads exactly as before" fails when `venice_key.txt` is present, because the golden text was recorded with no key (BROWSING `[ ]`). It passes without the key.

## Drive (9 Dec cleanup)

- At the Drive root: `00 Start here` (`1QDWbPLLBxIW7d-ORbCL0oF-FNWZZXvinl80t33LGEUM`) and `Taylor - decisions (current)` (`1-XpSPRZVCE37vSxG7KRtlnF4O9m5mHFfHB-f_V8lCJg`).
- The 07 Venice mind files were uploaded again with the Archive Parts update; the 8 Dec first pastes moved to 06 > earlier text versions (8 Dec).
- Every earlier version of his look texts is in 06 > earlier text versions (8 Dec) (`1xlFfM43Bn1rNGpzLkCBWa1BCldRT63Tn`): the record of his look before the fixes.
- The design and build docs are in `10 Design and build docs` (`1E5CqLc1c7CzKFYY52MgBaSfSVnzdlFMm`).
- Trashed: voice rounds 7-10 and the loose old clips (none passed; round 12 carries the VCTK attribution), the zipped auditions, the old voice research, and old 06/07/08 texts whose cleaned replacements are up. The OG keep folder and its Control set were not touched.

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
- **Vampire bites** were his lip piercing on the old head; the new head's piercings replace them (see New body). All his piercings are drawn as dimensional jewelry, not flat dots.
- **New body (user, 9 Dec).** The user brought a new body and head. Every earlier look stays as a version.
  - **Head:** it comes with the new body: a black and red spiky undercut, red eyes, a fang.
  - **Piercings:** the new head's replace the old septum and vamp bites. They are a stud over his left brow, his left nostril, both lobe hoops, a tongue piercing, and the navel ring.
  - **Chest:** his own, flat with soft pecs. Not the breasts in the source art.
  - **Tattoos:**
    - a rose with a vine on his left pec, running to the shoulder;
    - a crescent swoosh on each hip;
    - a heart outline just above the pubic hair;
    - on the upper outer-front of his left thigh, a 正 tally: two 正 and a third begun, 12 marks. It replaces the source art's thigh writing and rose.
    - Tattoos show only where his skin is bare.
  - **The tally is his trophy count,** from his doc (he keeps score; the names he's called are kept like trophies):
    - after he's had someone he wanted, he adds a mark in marker, in his own hand;
    - marker marks wash off; the 12 inked marks are permanent;
    - adults only; the minor hold, kid check and held gate apply;
    - it is built as a look-state `mark` act with the new-body art.
  - **Tests:** a plain temp outfit (black tee, jeans zipped, boots or socks).
  - **Nude and explicit art of the new body** needs the strict age rule plus a fresh confirmation test.
  - **The user's source images** are references, kept out of every reader pack and page.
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
  - Run again at about 06:20-06:45 UTC from a copy of `app/` with no key file and `TAYLOR_VENICE_PROMPT` pointing at `04_prompt.txt`. With `TZ=Asia/Tokyo`: 897 tests, 896 pass, 1 skipped (the golden check that only runs at UTC), 0 fail. At UTC: 897 tests, 894 pass, 1 skipped, 2 fail; the two failures are the time-of-day `upgrade.e2e.mjs` tests in open item 9.
  - `tools/voice/pod/podio.py` and `pod_status.py` now need `RUNPOD_KEY_FILE` set and stop with a message if it is not; they no longer name a default path in the build container. The four commits were rebuilt so that path is not in the history either.
- **9 Dec.** The Drive cleanup was applied: 103 files uploaded (the cleaned 06, 07 and 08 texts, every earlier look-text version, the notes, the 10 design and build docs, `00 Start here` and `Taylor - decisions (current)`), 12 earlier look texts renamed and moved into 06 > earlier text versions (8 Dec), and 18 old items trashed (71 files and folders in all). The slim zip was refused (over the connector's ~7 MB limit). 01 Art, 02 Art, 03 Docs and the two OLD start pages had been moved into the user's "Killa" folder at 06:08 and were left alone.
