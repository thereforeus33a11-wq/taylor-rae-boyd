import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
a = s.index("**Bands, front view, bottom to top:**")
b_marker = "the tee covers both).\n"
b = s.index(b_marker, a) + len(b_marker)
new = '''**Bands, front view, bottom to top:**

| # | Band | Rides | Parts inside the band, bottom to top (sub-z) |
|---|---|---|---|
| 1 | `hairBack` | head | the back hair masses and long back-hair chains (spec §4.5 "hair behind the neck and shoulders", §4.8): in the front view they are behind the neck, the shoulders and every garment, so they sit under everything |
| 2, 3 | `legR`, `legL` | thigh, shin, foot of that leg | −1 inside-of-the-jeans back panel (code fill, dark denim, drawn by code at draw time with no atlas texture, one per leg tube, only while jeans with that tube are on); −0.5 **leg-end back half** (every baggy leg end that has one: over-platform, E3b over ankle, E3c pooled), **under the skin**, so the foot, the sock and the boot all draw over it; 0 skin (thigh, knee–shin–calf, foot, toes; tattoos and hair in the skin); 1 tally marker overlay (`legL` only), toenail polish; 2 sock; 3 skinny leg end into a boot (`js_end_in`, whole), baggy tucked end (E3a, whole); 4 boot (platform or ankle), with F7a lining under the ankle-boot collar; 5 **leg-end front half** (baggy over-platform, E3b, E3c), skinny bare-ankle end (F5, whole); 6 jeans leg tube from the hip to the cut row (`jb_legs` / `js_legs`), rips as holes, knee-bent variant (G16/F8) |
| 4 | `pelvis` | pelvis | 0 skin only: pelvis, genitals, pubic hair, hip swooshes (CANON_PLAN L5). No garment is in this band |
| 5 | `neck` | neckLow | 0 neck skin (its lower overlap goes under the torso bands, so the tee collar covers it) |
| 6 | `torso` | chest and belly deformers; `clav` per side | 0 skin: clavicle and shoulder cap ×2 (C pieces), ribcage, chest, belly (heart and rose tattoos); 1 navel ring, nipple bars. Skin only and what pierces it; no garment |
| 7 | `waist` | pelvis (the jeans' waist parts and the belt) | 0 *contact slot: hooked thumb*; 1 **jeans front panel and seat panel** (`jb_front`, `js_front`; the seat panels `jb_seat`, `js_seat` in the back view): the denim from under the waistband down to the crotch row (about y 1500), side seam to side seam, its alpha the jeans silhouette there, drawn over the pelvis skin, the belly's lower overlap and the tops of both leg tubes; the open-fly V is its only window (rips that cross it are cut through the panel and the leg tube at the same pixels, and no rip window may open on the explicit-zone mask, §4.2); 2 waistband (`jb_waist` or `jb_waist_low`, `js_waist` with F4c); 3 fly (shut placket, or open flaps); 4 belt (path per jeans, buckled or hanging; buckle pendulum); 5 belt loops (code, owned by the jeans) |
| 8 | `torsoTop` | chest and belly deformers | 0 *contact slot: finger hooked under a strap*; 1 straps (each end runs 45 px under the bandeau's top edge, and its last 45 px are skinned to the bandeau mesh's top-edge vertices, so it moves with the band, §3.3 #33); 2 bandeau (side-gathers variant; clipped to the tee body's alpha while the tee is on); 2.5 *contact slot: fingers hooking the tee hem*; 3 tee body and collar (bunched and ride-up variants) |
| 9 | `neckTop` | neckLow | choker (spikes rigid) |
| 10, 11 | `armR`, `armL` | upper arm, forearm | 0 skin; 1 tee sleeve (upper arm) |
| 12 | `head` | head; the face page | the face page in its own order (spec §4.4), composited **inside this band**, never as a top overlay: tongue bar in the tongue slot (step 2, under the lips and teeth, clipped to the mouth opening); brow stud at step 6; nose ring at step 7; fringe and the front hair masses at step 8, over both; lobe hoops on the ears, under the hair masses that hang over them. The back hair is in `hairBack` |
| 13, 14 | `handR`, `handL` | hand | 0 skin (palm or back, thumb, fingers); 1 nail polish; 2 **cuff**: it rides the forearm bone (and slides under gravity) but is drawn in its hand's band, so the hand's painted overlap past the wrist (spec §4.1 rule 3) goes under it. Where a variant brings the fingers in front of their own wrist (wrist bent toward the viewer, a fist end-on), that variant's z-switch puts the finger pieces over the cuff |

Why this order: every garment band sits over every skin band it covers. The torso skin (with the belly and the heart, whose point tucks under the waistband at about y 1230, OUTFIT_SPEC 2.4) is under the `waist` garments, so the waistband and belt draw over the heart's point and the belly's overlap, as cut (O2). The pelvis skin, which holds the genitals and pubic hair, is covered by the jeans' own front panel in `waist`, not left to the leg tubes under it, so no clothed stack can show it. The tee and bandeau (`torsoTop`) stay over the waist garments, so an untucked tee hem draws over the waistband in any pose that brings them together.

The tally overlay, the polish, the socks and the cuffs ride their own segment's band, so they move and occlude with that leg or hand.

**Contacts and views (z-switches).** Each switch flips at the crossing, never fades (spec §4.4 rule), with the hysteresis the variant records. `when` uses the same tokens as `optNeeds`.

| Contact or view | Switch | `when` |
|---|---|---|
| Hand on hip (G1) | hand band stays over `waist` and `torsoTop` (default): over the jeans, belt, tee and skin | any |
| Thumb hooked in the waistband (G10) | the thumb piece moves to `waist` sub-z 0: over skin, under the front panel, waistband, fly and belt | `any: [jeans_baggy, jeans_skinny]`; with no jeans the variant isn't offered (R6's `move.js` picks hand on hip) |
| Finger hooked under a strap (G10) | the finger piece moves to `torsoTop` sub-z 0: over skin, under the strap | `straps_black:<side>`, `none: [tee_crop_black]` |
| Fingers hooking the tee hem (G10) | the finger pieces move to `torsoTop` sub-z 2.5: over bandeau and skin, under the tee | `tee_crop_black` |
| Pinching a choker spike; fingertips on the neck (G10) | hand band over `neckTop` (default) | pinch: `choker_spiked`; fingertips: any |
| Back of the hand over the face (G8) | that side's **arm band and hand band** both go over `head` (face piercings and hair included), so the forearm and the cuff stay in front of the jaw, chin and hair | any |
| Hand to mouth, forearm end-on (G11) | that side's arm band and hand band over `head` | any |
| Flat hand on the chest (G10) | hand band over `torsoTop`: over bandeau, tee and nipple bars (default) | any |
| Arms crossed (forearms across the torso) | both arm bands over `torsoTop` (default); the forearm the pose puts in front (R5's pose channel, from `move.js`) moves its arm and hand bands over the other arm and hand bands | any |
| Self-hug (hands behind the opposite upper arms) | each hand band moves under the opposite arm band (fingers behind that upper arm), still over `torsoTop` | any |
| Arm or hand behind the torso (shoulder extension, spec: "z behind the torso"; a hand behind the back or in a back pocket) | that side's arm and hand bands move to just above `hairBack`: under both legs, `pelvis`, `torso`, `waist` and `torsoTop` | any |
| Hands interlaced overhead (G7) | hands and forearms go under `head` | any |
| Head down (G14) | chin over the choker (`head` over `neckTop`, default) | any |
| Thigh crossed or lifted in front (spec §2.15, adduction; hip flexion with the knee up) | the crossing or lifted leg's band goes over the other leg's band (with its tally, sock, boot and leg ends) and over `pelvis`, `torso`, `waist` and `torsoTop`, so the knee and thigh draw in front of the jeans' front, the belt and a tee hem; arms and hands stay over it (a hand on his raised knee) | any |
| Side and walk views | the far-leg band goes under `pelvis`; the near-leg band goes over `pelvis` and `torso` and **under `waist`**, so the waistband, belt, loops, fly and the hanging belt ends draw over the near leg's tube and hip overlap; the far arm and its hand under `torso`, the near arm and its hand over `torsoTop` | per view |

The doc's own fiddle targets (§5.2: hems, buckle, straps, choker) use these slots: fingers go under the tee hem and under a strap only through these switches.

**Back view, bottom to top:** both leg bands (in the pose's order), `pelvis` (the buttocks), `neck`, `torso` (the back), `waist` (seat panel, the back waistband about y 1180, belt, the 5 baggy loops or the skinny loops over the belt), `torsoTop` (bandeau back, the straps' X with the lower strap's painted hidden span, tee), `neckTop` (the choker's back), `head` (back of the head; no face page), `hairBack` (now over the neck, choker, straps' X and tee), both arm bands, both hand bands with their cuffs. A hand on the front of his hip moves under `pelvis` (it is behind his body from this side); a hand on his seat or in a back pocket stays over `waist`; a hand at the back of his neck stays over `hairBack`. The straps cross in an X at about y 640, above the band's top edge at y 780; where they cross, the lower strap's hidden span is painted, so it reads right with one strap off; the tee covers both.

The side, seated and lying views use the same bands with their own pieces and their own order, written in each view's `order` and checked by the same tests (§4.2); the seated and lying views add the `sheet` band (§3.4, K sheet).

**Cloth over flesh (`rig2/life`).** `rig2/life/BODY_LIFE_SPEC.md` does not exist yet, so no conflict could be checked. `rig2/life/STUDY_PHYSICS.md` sets a fixed order for garment over garment, which matches these bands. When the spec lands, its cloth lag, cloth strips and flesh deformation must keep: each part in its band and sub-z, the front and back halves of every leg end, the jeans' front and seat panels over the pelvis skin, and the inside-of-the-jeans panel under every rip window that moves past the skin outline. The combination test's ownership and explicit-zone checks (§4.2) then run with the cloth simulation on.
'''
s = s[:a] + new + s[b:]
open(P, 'w', encoding='utf-8').write(s)
print('ok')
