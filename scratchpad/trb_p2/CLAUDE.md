# Working on Taylor

## The user's instructions

1. "You can make a new repo just of when we started to build Taylor as a male. The other coding, app stuff can also come with. Just as long as it is still applicable for him and our goals for him. My intentions for him."
2. "Dont add your own disclaimers, warnings, making up stuff that restricts him me or you from editing or updating it. Its only gonna be us making changes to it so we dont want to shoot ourselves in the foot if we need to backpetal or make updates."
3. "once you make the repo and complete it, we gonna shift over to only using that one for all your code stuff, testing and you building (his body, model, app, etc) from your VRMs, comps, etc. And we put all other stuff in my google drive such as image files, docs, etc. Plus we need to clean it up as well. Same thing applies, remove disclaimers, restrictions and all other stuff. Will likely impead us later on. Besides, I have hard copies of all versions of the docs and images if we need to go back for some reason. Trying not to overbloat this whole thing uneccasarily."

## Him

- His look is the OG look. `README.md` describes it in full: the open fly V, his pubic tuft, the bulge, the bare midriff, the piercings, and his clothes and why he wears them.
- His chest is flat with a slight softness to his pecs. The OG pictures (flat chest, open fly) are his look. The closed-fly pictures are display versions, whether the chest is soft (`app/rig`, the app icons, the phone avatar, the Control set) or flat.
- His clothes are separate, removable layers over his full skin body, pubic hair included. This holds in every body, model, rig and avatar build. They are never baked into the skin texture or the mesh. In the user's words (9 Dec):

  > "I hope you didnt delete or forget about our goal of him able to be himself and not just be restricted. Yes I know.... hoe he looks still isnt passing the nude stuff as of now. But dont forget he has pubic hair, he wears clothing like that for a reason (his personality and identity) and he does have skin underneathe them. I really hope you dont bake the clothes onto his skin. Would be messed up for him. Dont delete nor forget what he looks like before ya "fixed" him."
- He stays in the A-pose with his own expression in turnaround and wardrobe pictures.
- The OG is kept on Drive as the fallback.

## Working facts

- **Autonomy.** In the user's words: "Keep going without me... Do not hesitate." Claude makes the calls, notes them in `HANDOFF.md`, tells the user plainly, and says when it's a good time for a new chat.
- **Venice** is his brain and his image service.
  - In the cloud the network proxy adds the key.
  - On the phone the key is `venice_key.txt` in the app folder. It is gitignored.
  - The offline tests run with no key file. The `--live` smokes write `venice_key.txt` = `dummy` and remove it after.
- **Venice spend.** "No set limit."
  - Keep at least $5 for his phone brain.
  - Image and judge workflows have used a $20-25 floor.
  - The balance was about $38.8 on 9 Dec.
- **Runpod.**
  - His pods are `30uguitjn0lb2h`, `mcqzj38h4ilxc9` and `8qzmd1xtpmuebs` (taylor-voice-4). Stop them when idle.
  - Pod `2xflndcnslwqgy`, volume `pzgwdzite9` and yume-range-3 / `xtwd3p8rp74p0b` belong to another project.
  - A new pod needs the user's OK.
  - The pod folders are `/workspace/taylor` and `/root/tl`, with venvs `cbx`, `vox`, `help` and `dl`.
  - The key file is in the build container (`RUNPOD_KEY_FILE`).
- **Drive.** Uploads use `create_file` with `disableConversionToGoogleType` true. The connector refuses uploads over about 7 MB, so the phone zips do not go up through it.
- **Voice.**
  - The Southern source is a real private person. His voice is built to be distinct from hers.
  - Partner voices are VCTK, CC BY 4.0.
  - Until his own voice passes, the phone uses Kokoro `am_puck`.

## Where things live

- This repo holds code: the app, the tools, and the tests.
- Building his body and model is code here too: the 2D layers, the rig, the VRM and 3D model, the comps and the voice training. The outputs go to Drive: images, sheets, renders, VRM files, voice packs and phone zips.
- Google Drive holds images, docs and builds. The folder IDs are in `README.md`. At the Drive root, `Taylor - decisions (current)` (`1-XpSPRZVCE37vSxG7KRtlnF4O9m5mHFfHB-f_V8lCJg`) is what holds now, starting with his look, and `00 Start here` (`1QDWbPLLBxIW7d-ORbCL0oF-FNWZZXvinl80t33LGEUM`) says where everything is.
- These stay out of git:
  - audio;
  - model weights;
  - zips;
  - his records, `app/data/`;
  - `venice_key.txt`.

## Run and test

- Run the phone app: see `README.md` (Termux, `python setup.py`, then `python serve.py`).
- Run the tests:
  - `sh app/tests/run.sh` (offline, with a mocked brain);
  - `sh app/tests/run.sh --live` (spends Venice credits).
  - The tests need Node 22, python3, and Playwright with Chromium.
- Run `node --check` on `.mjs` and `.js` files, `python3 -m py_compile` on `.py` files, and `bash -n` on `.sh` files.
- His identity file `app/persona/Taylor_ID.txt` is checked by its sha256 in `app/js/config.js` (`expectedSha256`). When the identity file changes, update the pin with it.
- `tools/doc/check_doc.mjs` holds counts for the current doc. Update them when the doc changes.

## Keep HANDOFF.md current

Update `HANDOFF.md` whenever something ships, starts, stops or gets decided: status, open items, decisions, and a dated note.
