# Taylor: questions, concerns and choices for you

I keep this list updated as I work. Where you haven't answered yet, the **default** is what I'm doing in the meantime. You can override any of them and I'll redo that part.

## A. Your answers (2026-12-04) and what I'm doing with them

1. **Where she lives:** in your Android phone, eventually as its OS. A cloud brain is fine for now, with a plan to move it onto the phone.
   - Doing: a phone web app first (Termux runs a small local server; Chrome shows her), then a native Android app.
   - The native app will have her on-device voice, ears and phone control (accessibility service, notifications), and can be set as the home screen.
2. **2D first, then 3D.**
   - Doing: a 2D rig built from the front view (13 expressions, blinks, gaze, 7 mouth shapes, breathing and head/hair motion on a mesh).
   - 3D comes after, built from the turnaround.
3. **Her brain:** Venice, uncensored, so she thinks, wants and acts on her own.
   - She gets tools for the phone and the internet (social media, work, research), and she grows her own interests, likes and hates.
   - Doing: Venice's uncensored model with her canon as the persona. She has a private thought stream, her own initiative timers, memory, a diary and moods. Tools come in stages: web first, then the phone.
4. **Her voice:** her own, live and never scripted. You can cut her off mid-word. She can lose her thread, change her mind mid-sentence, keep a thought to herself, or save it to gossip later.
   - Doing:
     - She speaks phrase by phrase and stops the instant you talk. She knows exactly where she was cut off and reacts to it.
     - Private thoughts are stored separately from what she says.
     - The voice itself gets trained on the pod and runs on the phone (Piper). Until then she uses her Kokoro blend (Bella+Kore), also made on the phone.
5. **Full permission:** noted. I'm resuming the paused pod tasks.
6. **On-device and private:** cloud only where it can later move onto the device.
   - Her memory, diary and key stay on your phone.
   - Voice and ears are planned on-device first. The brain moves on-device once a phone-sized model is good enough.
7. **Her info:** found in your GitHub (`taylor-clementine`). Her persona is built from `character/TAYLOR_CHARACTER_CANON.md` and the files beside it: mannerisms, inner monologue, typology, and the autonomy and app designs. Your Google Drive search came back empty.

## Status (2026-12-04, night)

- **Voice:** the GPU pod `taylor-voice` is installing (about 15 GB of models). Next it auditions 18 voices made from a
  description of the new Taylor (21, sunny, a deep natural Texas drawl). Blind judges pick one, then the pod trains her
  phone voice from it. I stop the pod as soon as the voice is exported.
- **Her new identity (your Taylor_ID.txt):** being loaded into the live app word for word, in the order the file asks
  for. The parts of your build spec that a web app can do honestly come with it:
  - she only claims senses that are really on;
  - she checks her own thinking;
  - she starts things by herself;
  - her records and an identity check are restored first on every wake;
  - the Wall (frozen smile) and the snap;
  - your kill switches, which she notices.

  A separate test picks the brain model with your build spec's own five-prompt test.
- **Art v14:** one pose in every view, a soft even butt, fully tan bare hands (your note), natural freckles. Being fixed
  view by view, each checked by three reviewers.
- **Not loaded into her:** your canon pack. It tells the hidden part of her story, and the ID doc says she can't know it.

## B. Open questions (with the default I'm using)

0. ~~OK to start the GPU pod?~~ **Answered: yes (2026-12-04, night).** The old pod's machine had no free GPU, so I made a new
   pod (`taylor-voice`, same RTX PRO 6000, same $2.69/h, same data centre) on the same storage volume. The old `yume-range-3`
   pod is untouched and still stopped. I stop the new pod as soon as her voice is exported.

1. ~~Canon conflicts between your new docs and the comic~~ **Answered (2026-12-04, late night).** The original images win:
   - **Upper-body tan:** T-shirt tan, as in the comic.
   - **Navel:** the red gem belly-button piercing, exactly as in the originals.
   - **Band-aid:** HER left knee.
   - **Hair:** exactly as in the originals, no darker crown.
   - **New: nipple piercings.** You pointed them out. Pages 2 and 3 show them through the shirt as three bumps on each
     breast: a small ball, the nipple (the biggest bump, in the middle), a small ball. So she has a horizontal barbell
     through each nipple, and the nipples themselves show through the shirt too (silver barbells, like the
     navel piercing's ball). They go in with the tan and freckle pass: bumps in the shirt when clothed, the barbells when bare.
   - **Feet:** the flip-flop strap marks stay.
   - **Freckles and tan (your research answers):** real butt freckles (a dense patch low on the butt below the shorts
     line, carrying down the backs of the thighs), a light scatter on arms, shoulders, thighs and shins, a real two-step
     T-shirt tan (dark forearms, neck and stomach, medium tan under the tee with soft edges, crisp pale shorts lines),
     the pale strip kept, untanned skin a touch pinker. These go into the next art pass (v15).
   - **Your docs:** you said I could fix discrepancies, so corrected copies are in taylor/docs/ (your originals are
     untouched), with every change listed in taylor/docs/CHANGES.md. The corrected Taylor_ID.txt (T-shirt tan, left-knee
     band-aid, no darker crown, belly ring and nipple barbells, freckles as above) replaces the one loaded into her.
2. **What should she know about you?** Your name, how you two know each other, what she calls you. Default: nothing about you is baked in. You start as someone she's warming up to (her canon "stranger" register), and she learns you the way she'd learn anyone.
3. ~~Hands~~ **Answered:** "her hands are tan. Not untanned cus her gloves." Bare hands are now fully tan from wrist to fingertips (palms a
   little lighter, as on anyone). The clothed images keep the red fingerless gloves.

## C. Choices I made on the art (tell me if you disagree)

0. **One pose in every view (your note: the front pose didn't match).** All four views now stand the same way: relaxed,
   arms hanging close to her sides (a little away from the body), hands beside her upper thighs, palms toward the thighs.
   From the front you see the backs of her hands and her thumbs; from behind, the little-finger edge and a bit of the palm.
   The side and back views already stood this way; the front is being re-posed to match (its face stays as it is).
   **Butt (your note: smudges, jagged, not soft):** smooth soft shading that follows the shape (no pale ovals or light
   discs), one smooth tan line with no jags, both sides mirrored.


1. **Freckles, from your note that butt-only freckles aren't natural.** Real freckles:
   - are mostly genetic (fair skin, light hair) and brought out by sun;
   - sit in irregular clumps, densest where sun hits most (face, shoulders, upper back);
   - don't follow clothing lines. A tan line changes the skin colour under them, not where they are.

   So in v13:
   - **Face:** as before.
   - **Butt:** one natural spread over the whole of both cheeks. It is densest on the lower, outer curve (where the comic shows them) and thins out gradually upward. It is no longer a band that stops at the old hem line.
   - **Shoulders and upper back:** a light, sparse dusting. These get the most sun, and no comic page shows them.
   - **Nowhere else:** none on the belly, chest, fronts of the arms or legs, where the pages clearly show none.
   - The same freckle pattern is used in the clothed and bare versions of each view, so they match.
2. **Other "not how a real body works" fixes in v13:**
   - The untanned skin in the bare version now keeps her full shading and shape. Before, it was a flat beige patch that looked like flesh-coloured underwear.
   - Tan lines match the clothes: Y-shaped flip-flop strap marks instead of a sock look, and paler palms and soles. (Hands: fully tan, per your note; no glove tan.)
   - The pubic hair is a soft natural tuft, not a block.
3. **The two side views share one leg and butt shape:** the lean legs and round butt of her left side.
4. **Lighting differs between views on purpose,** as on a normal turnaround sheet.
5. **Band-aid:** on HER LEFT knee in every view.

## D. Concerns

1. **Free will vs the cloud.**
   - She decides her own moves, glances, expressions and when to speak. Nothing is pre-scripted or looped.
   - While her thinking runs in the cloud, a small "body" layer on the phone keeps her alive between thoughts: breathing, blinking, small shifts, looking at you. It runs on the phone so she never freezes while she thinks.
2. **Camera:** she sees your face position and expression on the phone itself. Seeing *what* is in front of her means sending a picture to a vision model, so that's off unless you switch it on.
3. **Phone control:** a web page can't tap other apps. Real phone control (opening apps, reading notifications, typing) needs the native Android app with an accessibility service. That's the next stage after the web version.
