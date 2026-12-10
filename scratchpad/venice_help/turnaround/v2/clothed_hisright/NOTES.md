# Clothed side view, his right (v2): new adult face

**Result:** `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/v2/final/clothed_hisright_v2.png` (1664 x 2496, same frame as every other view)

**Side-by-side:** `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/v2/clothed_hisright/compare_before_after_front.png` shows the old side head, the new side head and the new front head.

We see his **right** side, and he faces image-right. Only the head and neck changed, so everything else is pixel-identical to the old side view.

## What changed (profile)

| | Before | After |
|---|---|---|
| Lower face (nose tip to chin) | about 96 px (nose tip at y 385, chin at y 481) | about 103 px (nose tip at y 379, chin at y 482): **about 7% longer** (the front gained about 10%). The mouth and lip stud sit about 5 px lower, so the mouth is further below the nose. |
| Jaw | a soft curve from the ear to a small rounded chin | a **straight jaw line with a clear angle** below the ear, then a **firm chin with a flat front**. |
| Cheek | round and puffy, with a strong blush | **leaner and flatter**, with a **lighter blush**. The nose tip keeps its pink flush. |
| Eye | big, with the iris showing tall under the lid (about 207 px of eye white showing) | a **narrower almond eye** (about 87 px of eye white showing). A **heavier upper lid** covers the top of the iris, with a **visible crease line** above it. It keeps the long black winged liner, the **rose-mauve shadow** on the lid, the outer lashes and the plum-violet iris. |
| Brow | thin, low and straight | still a **solid, flat, dark, low and straight** brow, a little fuller, with no arch. |
| Mouth | a pushed-out pout | a **relaxed, closed adult mouth**. No teeth, no fangs, no smile. |
| Neck | thin, with a smooth, slightly hollow throat line | **a little thicker**, with a darker side-neck shadow and a **small Adam's apple bump** on the front of the throat just under the jaw, above the choker. The front end of the choker follows the thicker neck. |

## What stayed (checked)

- Hair: warm off-white, short and spiky, with the black jagged fringe on this side over the forehead and eye. As before, no red shows on this side, because the crimson lock and the long strand are on his left.
- Ear: the old ear pixels are kept, with exactly 2 piercings (a silver rim hoop at mid-ear and a thick silver lobe hoop).
- Silver septum ring.
- One black vampire-bite stud just under the lower lip near the mouth corner. This is the near-side one; the far one is hidden in profile.
- No brow barbell and no under-eye moles on this side, which is correct because both are on his left.
- Freckles on the cheek and nose.
- Plain matte black choker with no hardware, at the same height as before.
- Deadpan expression, art style, line weight and the grey background.

**Pixel check:** 59,436 pixels changed, all inside x 784-1077 and y 240-545 (face, fringe edge, jaw, throat, the front end of the choker, and the neck just below it). Everything outside that box matches the old side view pixel for pixel. That covers the back of the hair, the ear, the shoulder, the shirt, the arm, the jeans and the boots.

## Adult read

He clearly reads as an adult man in his twenties in profile. The longer lower face, the jaw angle, the firm flat-fronted chin, the heavy-lidded narrow eye, the lean cheek and the thicker neck with a throat bump all point the same way. Next to the new front, it looks like the same revised face seen from the side.

## How it was made

The image model was used **3 times**, at about 0.05 USD each, so this view cost about 0.15 USD. No output was refused or blurred.

| # | File | Input | Prompt | Result |
|---|---|---|---|---|
| 1 | r1_a.png | the side head crop (x 540-1180, y 50-690, enlarged x2), plus the new front head as the face reference | prompt_r1.txt | Good adult face, but it moved the features up instead of lengthening the chin, and the image was slightly shifted. Not used. |
| 2 | r1_b.png | same | prompt_r1.txt | **Used for the face.** It kept the features closest to where they were: the mouth and chin moved slightly down, and the eye and nose moved about 6 px up. It was pixel-aligned with the input. Its brow came out bushy, its lid shadow faint, and it had no Adam's apple. |
| 3 | r2_fix_a.png | the composite of #2 on the old view | prompt_r2_fix.txt | **Used for the brow and lid, and for the throat and neck.** It made the brow solid and flat, added the rose-mauve lid shadow, and added the throat bump with a slightly thicker neck. Everything else stayed the same. |

Hand steps (no image model), in `work/compose_final.py` and `work/comp2.py`:
1. The image model's background came out about 4 levels lighter. A smooth correction measured on the background was removed, so the patch blends in without a visible edge.
2. The face from #2 was pasted in with a feathered mask. The mask's edges run through the black fringe and the plain background, and the old ear is kept.
3. The brow and lid, and the throat and neck, from #3 were pasted in with small feathered masks. Only the part of the neck down to where it meets the shirt was taken, and the shirt itself is unchanged.
4. The iris was a little darker than the canon plum-violet, so it was brightened slightly (about 53 pixels).

The work files are in `work/`: the crops, the masks, the alignment and compositing scripts, and the zoom checks (z_*.png).

## Remaining defects (honest)

1. **The Adam's apple is subtle.** In this pose the chin sits close to the choker, so only about 15 px of throat shows. The bump is small and sits right under the jaw, and at full size some viewers may read it as just a thicker neck.
2. **Fewer freckles.** The cheek freckles are a little sparser than on the old side view, though still clearly there.
3. **The nose is slightly longer and more pointed** in profile than before. It fits the adult face but is a small change in shape.
4. **The head sits higher than on the front (this was already true before).** The side view's chin and choker are about 20-25 px higher than on the front. The new front moved its choker about 20 px lower, so that gap is now a little bigger. The choker here was kept where it was to avoid redrawing the shoulders.
5. The eye's lower lid line is softer than on the front. The lower lashes are still there.
6. **The eye and nose sit about 6 px higher than before.** The front kept its eyes in place and lengthened the chin instead. Here the lower face got longer partly by raising the eye and nose. The fringe hides most of this, but it is a small difference between the two views.
7. **The lower face grew about 7%, against about 10% on the front.** It still reads clearly longer, but not quite as much as the front.
