import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/HIM_DETAILS.md'
t = open(P, encoding='utf-8').read()

R = []
def r(old, new):
    R.append((old, new))

# ---- Portrait
r("His big plum-violet eyes are half-lidded under flat, low brows, with a black cat-eye wing. His nose and cheeks",
  "His big plum-violet eyes are half-lidded under low, straight brows angled down toward the nose, with a black cat-eye wing. His skin is pale and fair with a pink undertone. His nose and cheeks")
r("His glossy black skinny jeans are ripped down both thighs and the fly",
  "His glossy black skinny jeans are ripped down both thighs and across both knees, and the fly")

# ---- Hair
r("- **Height:** the tallest spike rises from the crown, just to his left of centre (about x 895, y 77), and its tip curls up and slightly back. The hair adds about a third more height above the brow line. Spiky tufts flare out on both sides. At its widest (about 431 px) the hair is about as wide as his shoulders.",
  "- **Height:** the tallest spike stands just to his left of centre. Its base is at about (920, 145) and its tip, the highest point of the figure, at (884, 72); it hooks up and toward his right (image-left). (Whether it also curls back can't be seen in a front view.) The hair tip is about 250 px above the brows, about 1.5 times the brow-to-chin distance, and the hair rises about 130 px (about 0.45 head) above the estimated skull top. Spiky tufts flare out on both sides. The widest single row is about 441 px (y 260, x 621-1062) and the full side-to-side extent about 469 px, about equal to his shoulder width (about 449).")
r("It falls as a heavy jagged fringe diagonally across **his right eye** and ends in 4-5 sharp points at about upper-cheek level. One point lands beside the nose bridge. The eye is still visible through the gaps. The black also covers the upper half of his right ear. It is a hard colour block",
  "It falls as a heavy jagged fringe diagonally across **his right eye** and ends in about **5 sharp points**. Only the longest, outermost point reaches his upper cheek, beside the outer corner of his right eye (about 745-757, 420-423). The inner points end at about eye level (y about 383-390): one crosses the inner part of the eye (about 809, 383) and one lands beside the nose bridge (about 828, 390); a thin strand also lies over the outer eye. The eye shows through the gap between the strands. Over his right ear, black fringe strands cover the front of the upper ear and fall across the inner ear to about y 420; white side wisps cover the top and outer rim. It is a hard colour block")
r("- **White centre lock:** a broad C-curved white lock runs from the crown along the image-right edge of the black panel. It ends in points between his brows.",
  "- **White centre lock:** a broad C-curved white lock runs from the crown along the image-right edge of the black panel. Its points end on top of the inner head of **his left brow (image-right)** (about x 850-873, y 295-336), just to the image-right of the nose bridge. (The point beside the nose bridge itself belongs to the black panel.)")
r("It is white down to about chin/choker level, then blends into **crimson** (#8E2025, brighter than the temple lock) for the last third. The red tip curls slightly outward (image-right) and ends at the top of his left shoulder/collarbone (about 965, 595).",
  "It is white down to about chin/choker level (the crimson starts at about y 500), then blends into **crimson** (#8E2025, lit #921E23, brighter than the temple lock) for the last third. The red tip curls slightly outward (image-right) and ends at the top of his left shoulder/collarbone (about 965-968, 595-598).")
r("It is about the length of his brow (about 85 x 20 px).",
  "It is about the length of his brow (about 87 x 21 px), angled about 38 deg down toward his left ear.")

# ---- Face / expression
r("It **tilts about 6 deg toward his right shoulder (image-left side lower)**, so his left eye sits about 14 px higher than his right.",
  "It **tilts about 6 deg toward his right shoulder (image-left side lower)**, so his left eye sits about 13-14 px higher than his right (pupil centroids: his right y 375.4, his left y 362.7).")
r("The eyes are heavy-lidded, the brows flat and low, and the mouth",
  "The eyes are heavy-lidded, the brows low and straight with the inner ends lowered (a sullen scowl, no arch), and the mouth")
r("He looks straight at the viewer.\n",
  "He looks straight at the viewer, with slight convergence (see Gaze).\n")

# ---- Brows and eyes
r("- **Brows:** dark brown-black (#1F1110), medium thickness, tapering into a thin tail. They are nearly straight and set low, with no lift. His left brow is fully visible. His right brow shows only a short flat piece under the black fringe.",
  "- **Brows:** dark brown-black (#1F1110, darkest #190C0C to #1F0F0F), low, straight-edged and **angled down toward the nose**, with no rounded arch. His left brow (image-right, fully visible, x about 858-935) is thickest (10-11 px) and lowest at the inner head (centre y about 336 at x 859), rises in a straight line to y about 319 at x 905 (about 19 deg in the image, about 13 deg once the 6 deg head roll is removed), then runs flat and thin (about 5 px) to the tail. His right brow shows only a short flat piece under the black fringe.")
r("- **Eyes:** large almond eyes, each about 1/3 of the face width, set wide apart.",
  "- **Eyes:** large almond eyes, each about 1/3 of the face width (eye opening about 60-68 px), spaced about one eye-width apart (inner corners about 64-70 px apart): normal spacing, not wide-set.")
r("  - **Lids:** the heavy upper lids cover the top quarter to third of each iris.",
  "  - **Lids:** the heavy upper lids cover the top quarter to third of each iris. A thin strip of white shows **below** each iris (the iris does not touch the lower lid), which adds to the heavy-lidded deadpan look.")
r("  - **Iris:** muted plum-violet (#5B335A, lighter ring #6A3B68, darker rim #462747). Both eyes match.",
  "  - **Iris:** plum-violet (#5B335A mid). The upper half is dark under the heavy lid and blends into the pupil; the colour shows as a brighter magenta-violet crescent along the lower part (#613A67 to #6E3D6C), with a dark rim (#462747). There is no separate lighter ring. Both eyes match.")
r("  - **Pupil and catchlight:** round black pupils, each with one small white catchlight at upper image-left.",
  "  - **Pupil and catchlight:** round dark pupils that merge into the lid-shadowed top of the iris. Only **his right pupil (image-left)** has a catchlight: one tiny dim pale speck (about 2 px, brightest #917D8C, not pure white) at its upper image-left, at about (773, 374). **His left pupil (image-right) has no distinct catchlight** (at most a faint grey speck at its top).\n  - **Gaze:** both irises sit slightly toward the nose, more in his left eye (about 23 px of white on the outer side against about 14 px inner) than his right (about 18 outer, 12 inner). He reads as looking at the viewer with slight convergence.")
r("  - **Sclera:** slightly pink-tinted white (#E8DBE0).",
  "  - **Sclera:** slightly pink-tinted white (#E8DBE0, range #E2D5D9 to #EEE2E3).")
r("  - **Lower lashes:** short and separate, about 4-6 on the outer half of each lower lid. There is no lower liner.",
  "  - **Lower lashes:** a thin dark lower lid line runs along the whole lower rim of both eyes, under the strip of white, with 4-6 short separate lashes hanging from its outer half. There is no heavy, thick or smoky lower liner.")
r("  - **Shadow:** dusty rose-mauve (#DBA9B7) up to the crease, with a glossy light streak across the lid (#EFC9C8) that deepens to rose-mauve (#B37578) at the crease and outer corner.",
  "  - **Shadow:** dusty rose-mauve (#DBA9B7) up to the crease, with a glossy light streak across the lid (#EFC9C8 to #EBC5C4) that deepens to rose-mauve (#B37578) at the crease and to a deeper #985158 at the outer corner of the crease.")
r("  - **Under-eye:** a soft pink-mauve flush that blends into the cheek blush.",
  "  - **Under-eye:** a deeper rose-brown shadow band directly under the lower lashes (#A96460 under his left eye, #B26D6C under his right), clearly darker than the cheek blush cores, fading down into the blush. It reads as tired/smudged under-eyes.")

# ---- Skin
r("  - **Outlines:** dark maroon-brown, #6C3C37.",
  "  - **Outlines:** dark maroon-brown to near-black maroon: about #6C3C37 on thin lit arm lines, #1E0101 to #421414 on the jaw, waist and other main contours.")
r("- **Freckles map** (reddish-brown speckles, #C07D78, about 1-3 px):",
  "- **Freckles map** (reddish-brown speckles about 1-3 px; cores about #A8625C, range #A45B57 to #B77770, with soft edges toward #C07D78):")
r("| Both shoulder caps | **medium-dense** (about 25 on his right, about 35 on his left) |",
  "| Both shoulder caps | **medium-dense**, about 30-40 each, with no reliable left/right difference |")
r("- **Beauty marks / moles (12 counted in total):**",
  "- **Beauty marks / moles (11 counted in total):**")
r("  - **2** small dark moles (#451817) stacked vertically under the outer corner of **his left eye** (image-right), just below the lower lashes. There are **none** under his right eye.",
  "  - **2** small dark moles stacked vertically under the outer third of **his left eye** (image-right), just below the lower lashes, at about (930, 391) and (931, 403): about 4 px each, 12 px apart. The upper one is darker (#451817), the lower one a little lighter (#572725); their cores are near-black maroon. A faint lighter dot just upper-right of the top mole (935, 388; #A76965) is a **freckle, not a third mole**. There are **none** under his right eye.")
r("  - **1** small dot at the base of the neck, just below the choker, on **his right** (image-left), at about (802, 552).",
  "  - **1** tiny dot (about 2 px) at the base of the neck, inside the shadow under the choker, on **his right** (image-left), at about (802, 552).")
r("  - **1** on the upper stomach just under the shirt hem, on **his right** (image-left), at about (741, 846).",
  "  - **1** on the upper stomach just under the shirt hem, on **his right** (image-left), at about (741, 846). It is a small vertical **dash** (about 2-3 x 6 px, #71433C) in the hem's cast shadow, not a round dot (medium confidence that it is a mole rather than a stray mark).")
r("  - **7** round brown moles (#935045, about 4-8 px) around the navel, none on the midline:",
  "  - **7** round brown moles (#935045, cores #7C3626 to #985E56, about 4-8 px) around the navel, none on the midline:")
r("The one at (936, 989) is the largest.",
  "The one at (936, 989) is the largest (about 8 x 8 px).")

# ---- Nose and mouth
r("- **Mouth:** small (about 42 px, about a third of the distance between his pupils) and **closed**, with the corners very slightly down.",
  "- **Mouth:** small (about 44 px, x 819-863, about 0.36 of the 123.5 px distance between the irises) and **closed**, with the corners very slightly down. The closed lip line is two dark strokes, one from each corner, fading to a lighter gap at the centre.")
r("  - **Upper lip:** thinner, with a soft cupid's bow, dusty rose (#C97676).",
  "  - **Upper lip:** thinner (about 8 px), a smooth low arc with an almost flat cupid's bow, dusty rose (#C97676).")
r("  - **Lower lip:** fuller and rounder, lighter (#D78D8C), with a slight sheen.",
  "  - **Lower lip:** fuller and rounder (about 10 px), lighter (#D78D8C to #D98989), with a pale highlight at the top centre.")

# ---- Ears
r("- **His right ear (image-left):** the upper half is hidden under the black panel.",
  "- **His right ear (image-left):** the top quarter to third is hidden (visible outline starts at about y 380; lobe ends at about y 458). White side wisps cover the top and outer rim, black fringe strands cover the front of the upper ear, and thin black strands fall across the inner ear to about y 420. The rim hoop and lobe hoop are fully visible.")

# ---- Piercings table
r("| 1 | Septum | centre | round horseshoe/circular ring, ends tucked up into the nose, no visible bead | polished silver (#D6C5C4, near-white glints, black outline) | through the septum; outer diameter about 28 px (about the nose-base width); hangs to about 8 px above the upper lip |",
  "| 1 | Septum | centre | round horseshoe/circular ring, a U about 28 x 20 px; both ends show as small dark rounded tips at the top, the end on his left (image-right) curling slightly inward; no visible bead | polished silver (#D6C5C4, near-white glints, black outline) | through the septum; outer diameter about 28 px (about the nose-base width); hangs to about 8 px above the upper lip; the nose-tip glint sits just above it |")
r("| 2 | Eyebrow | **his left (image-right)** | vertical barbell; 2 balls visible, one just above the brow and one just below it | black, glossy | outer third of his left brow, before the tail |",
  "| 2 | Eyebrow | **his left (image-right)** | vertical barbell; 2 balls (about 5 px) visible, one just above the brow and one just below it, about 15 px apart vertically | black, glossy | outer fifth of his left brow (about 80% of the way from the inner end, x about 921), about 15 px before the tail; the brow line passes between the balls |")
r("| 3 | Snake bite | his right (image-left) | ball stud | black, glossy, tiny white glint | just under the lower lip, a little inside the mouth corner |",
  "| 3 | Snake bite | his right (image-left) | ball stud (about 7 px) | black, glossy, with only a dim grey sheen (no clear white glint) and a pale outline halo | just under the lower lip, about 4-6 px inside the mouth corner (about 824, 472); sits about 3 px lower than #4 because of the head tilt |")
r("| 4 | Snake bite | his left (image-right) | ball stud | black, glossy | mirror of #3 |",
  "| 4 | Snake bite | his left (image-right) | ball stud (about 7 px) | black, glossy, with a small grey-white glint at its upper right (the brighter glint of the pair) and a pale outline halo | just under the lower lip, about 4-6 px inside the mouth corner (about 857, 469) |")
r("| 5 | Upper helix | **his left (image-right)** | ball stud / barbell end | dark gunmetal ball with a silver glint | sticking out of the top rim of the ear |",
  "| 5 | Upper helix | **his left (image-right)** | ball stud / barbell end | glossy black ball (possibly very dark gunmetal) with a white glint, the same finish as the snake bites and brow balls | sticking out of the top rim of the ear |")
r("squared jaw with about 4 teeth)",
  "squared jaw with exactly 4 teeth separated by 3 dark gaps)")
r("More piercings may be hidden under the hair on the upper half of his right ear.",
  "More piercings may be hidden under the hair on the upper part of his right ear.")

# ---- Neck and choker
r("- **Neck:** slender. Only a short strip shows between the chin and the choker, shadowed by the chin.",
  "- **Neck:** slender. Only a short strip (about 12-16 px) shows between the chin and the choker, in shadow (#8C5C56).")
r("It is about 20-22 px tall (about 1/5 of the neck width), the same width all round, and dips slightly at the centre front.",
  "It is about 21-23 px tall (about 1/5 of the neck width), the same width all round, and dips slightly (about 4 px) at the centre front. It wraps the neck at about x 800-899. It casts a darker shadow band (#8C635C) across the base of the neck below it.")
r("His right collarbone is mostly hidden under the shirt strap.",
  "The inner half of his right collarbone shows as a faint line from the throat notch (about 837, 583) out to the shirt strip (about 770, 565), inside the shadow under the choker; only its outer half is under the shirt.")

# ---- Gloves
r("  - They cover the wrist, palm and back of the hand.",
  "  - They cover the wrist and palm. Only the palm side and the edges are drawn (palms face the viewer); the back of the hand is not shown but is presumably covered.\n  - Palm side: a rounded padded thumb/thenar panel outlined by a seam/edge line, and a crease or seam across the palm just above the finger stubs. His left glove has a small split between the first two stubs.")
r("  - A short **thumb tube** covers only the base of the thumb, cut straight across.",
  "  - A **thumb sheath** covers the lower half of the thumb, ending in a straight, slightly rolled edge just below the thumb knuckle (on his right hand at x about 280). The outer half of the thumb (about 55-60 px) and the nail are bare.")

# ---- Shirt
r("  - A narrow finished band runs along the edge.\n  - **3 lens-shaped torn slits** sit just under the neckline: about 38 px, about 23 px, and a small one at the top of the sleeve near the outer shoulder.\n  - 2 thin thread spikes stick up from the edge between the first two slits.",
  "  - A narrow finished band runs along the edge, with a visible stitch/edge line running parallel about 5-8 px below it, from the strap at his right neck base across the chest to the top of his left sleeve. The slits are cut into this band.\n  - **3 lens-shaped torn slits** sit just under the neckline: about 37 px (x about 894-931), about 24 px (x about 948-971), and about 21 px at the top of the sleeve near the outer shoulder (nearly the same size as the second).\n  - 2 thin thread spikes stick up from the neckline edge: one above the image-right end of slit 1 (x about 918) and one between slits 1 and 2 (x about 935).")
r("- **Sleeves:** short and flared, ending at about mid upper arm and standing slightly away from the arm. The raw, frayed hems slant (higher on the outside).\n  - **His right sleeve (image-left):** 1 small oval hole just above the hem, 1 scalloped bite notch, a tiny torn gap at the outer corner, and a small pointed nub at the top-outer corner.\n  - **His left sleeve (image-right):** slit #3 near its top, a sharp fray spike at the top-outer corner, 1 larger oval hole at the hem (about 20 px) bridged by a thread with a small fang below, and 2 jagged pointed tails at the bottom-outer corner.",
  "- **Sleeves:** short and flared, ending at about mid upper arm and standing slightly away from the arm. Both hems slant higher on the outside (his right: outer corner y about 725, inner end about 785; his left: about 740 and 787). A lighter grey edge strip (lit edge or edge band) runs down the outer edge of both sleeves from the top-outer corner to the hem.\n  - **His right sleeve (image-left):** a **clean cut hem** with no fringe or spikes: 1 small fully enclosed pink oval hole just above the hem (about 627, 742), 1 scalloped bite notch, and a small pointed nub at the top-outer corner. A tiny near-white speck (about 3 px, at 594, 730) at the hem's outer corner is a highlight (or at most a pinhole showing the arm's rim light), **not a tear**.\n  - **His left sleeve (image-right):** a **torn hem**: slit #3 near its top, a sharp fray spike sticking out sideways (out and down) just below the top-outer corner (about 1085, 678), 1 larger oval hole at the hem (about 20 px) bridged by a thread with a small fang below, and 2 jagged pointed tails at the bottom-outer corner.")
r("- **Total openings:** 5 (3 neckline slits on his left plus 1 hole in each sleeve). There are **no holes on the chest or the print**.",
  "- **Total openings:** 5 (3 neckline slits on his left plus 1 hole in each sleeve; the white speck on his right sleeve corner is not counted). There are **no holes on the chest or the print**.")
r("  - **Position:** centred on the chest across the fullest part, about 243 px wide (about 75% of chest width), with letters about 100-118 px tall. It bends a little with the chest and drifts slightly lower toward his left.",
  "  - **Position:** centred on the chest across the fullest part, about 237-243 px wide (x about 728-965, about 75% of chest width), with letters about 100-118 px tall. It bends a little with the chest and drifts lower toward his left (letter bottoms from y about 772 on the first E to about 787 on the final E).")
r("  - It has 2 claw/fang teeth near the centre (a thin hook just to his right of centre, a longer fang just to his left).\n  - **His left (image-right) corner hangs about 20-25 px lower** than his right.",
  "  - It has 2 fang teeth, each about 60 px either side of the belly midline (x about 843): a small curled hook on his right (image-left, x about 777-789) and a longer downward fang on his left (image-right, x about 897-914).\n  - **His left (image-right) corner hangs about 20-25 px lower** than his right: it ends in a single pointed tip at about (955, 882-886), the lowest point of the shirt; his right corner bottoms out at about (724, 861); the centre of the hem is at about y 830-841.\n  - The side edges below the sleeves are jagged: 2-3 small torn notches run down his left (image-right) side to the low pointed corner, and his right (image-left) side has one small notch at about (707, 827).")
r("- **Fit:** snug and pulled taut, smooth across the front of the chest. A few faint diagonal tension folds run from his right strap toward the chest. The sleeves and the lower band are looser.",
  "- **Fit:** snug and pulled taut, smooth across the front of the chest. A few faint drag folds radiate from his right (image-left) armpit/sleeve seam (about x 660-705, y 650-700) down and inward toward the outer side of his right chest; the strap and the front of the chest are smooth. The sleeves and the lower band are looser.")

# ---- Chest
r("  - It runs from the neckline (about y 660) to the under-curve (about y 800-810).",
  "  - The neckline crosses the midline at about y 618 (about y 633-641 over his left chest). The rounded mounds show from about y 650-685 down to the under-curve at about y 800-810.")

# ---- Jeans
r("- **Waistband:** the top edge is folded outward/down on both sides of the fly like lapels, with a lighter topstitch line.",
  "- **Waistband:** the top edge is folded outward/down on both sides of the fly like lapels, with a lighter topstitch line. On his right hip a waistband lower seam line runs diagonally from the belt loop to the fly flap (about (634, 1088) to (684, 1106)). On his left hip the turned-out band is edged with two parallel lighter topstitch lines.")
r("- **Pockets:** one front scoop pocket on each side. Each curved opening runs from near the folded flap, arcs down and outward to the side seam (about y 1110-1160), and lies flat.",
  "- **Pockets:** one front scoop pocket on each side. Each curved opening is drawn as a double-line (stitched) arc that runs from near the folded flap, arcs down and outward to the side seam (about y 1110-1160), and lies flat. His right pocket (image-left) has a small pale diagonal stitch dash (bartack) at about (660, 1111); there is no matching dash on his left pocket.")
r("  - His left (image-right) loop is a small dark tab.",
  "  - His left (image-right) loop is a small dark tab (waistband notch at about (1030, 1080)). A second small dark tab sits where his left pocket opening meets the side seam, at about (1058, 1158).")
r("showing the dark plum-brown **inner facing** (#2A2129 to #3D3037). It carries **the one button**",
  "showing the dark plum-brown **inner facing** (#241C23 to #2F232D). It carries **the one button**")
r("  - **His left flap (image-right):** a rectangular tab folded outward/down, with the same inner facing and a double topstitched border along its lower edge. It has **1 small dark round dot** near its lower inner corner (a buttonhole end or a dark rivet).",
  "  - **His left flap (image-right):** a rectangular tab folded outward/down (vertical outer edge at x about 984, spanning about y 1083-1174), with the same inner facing and a double topstitched border along its lower edge. It has **1 small dark round dot** in its **lower outer (image-right) part**, at about (963, 1151), about 21 px from the outer edge and just above the double topstitching. It mirrors the brass button (both about 124 px from the midline) and sits about 29 px lower than the button; likely the buttonhole end (or a dark rivet). The zipper teeth on that side end at the tab's lower inner corner (about 942, 1170).")
r("  - **Slider and pull:** silver, at the very bottom of the V (fully open). The rectangular pull tab (about 35 px, rounded corners, small window near its lower end) hangs straight down and rests on top of the bulge.",
  "  - **Slider and pull:** silver, at the very bottom of the V (fully open). The slider is at about (824-834, 1205-1218); the rectangular pull tab (about 16 x 25 px, y about 1214-1239, about 35 px with the slider; rounded corners, small window near its lower end) hangs straight down and rests on top of the bulge. The centre seam continues straight down from the bottom of the tab.")

# ---- Pubic hair
r("- **Colour:** dark brown to near-black (#351F1F, tips #583330).",
  "- **Colour:** dark brown to near-black (#351F1F, darkest core about #221516, tips #583330).")
r("  - About 80 x 80 px (about y 1118-1205), about the width of the belly-blush core.",
  "  - About 75-90 px wide x 75-80 px tall (about y 1118-1200), about the width of the belly-blush core.")

# ---- Bulge
r("  - The fabric is pulled **taut and smooth** over it, with no wrinkles on the mound. The fabric over it is slightly darker (#1B191F).",
  "  - The fabric is pulled **taut and smooth** over it, with no wrinkles on the mound. It is the same near-black as the rest of the jeans (samples #161419 to #28252C); its form is shown by shading, not a darker fabric tone.")
r("  - A soft grey sheen sits on its upper half on his left (image-right side), and a thin dark contour line runs along its image-left edge.",
  "  - A soft grey sheen sits on its upper half on his left (image-right side), and a darker contour runs along its lower image-left edge.")
r("  - **Diagonal stretch creases** run from the outer hips/groin down and inward to its sides: **2 bands on his right (image-left)** and **1 clear line on his left (image-right)**, with gloss along them.",
  "  - **Diagonal stretch creases** run from the outer hips/groin down and inward to its sides: about **2 on each side**, more pronounced and glossier on his right (image-left); the second crease on his left (image-right) is fainter (low confidence on the exact count).")

# ---- Legs
r("- **His right leg (image-left): 3 clusters, about 7 openings.** These are bigger and fewer than on his left, on the front of the leg.",
  "- **His right leg (image-left): 3 clusters, 6 frayed openings** (the knee diamond is one frayed frame holding 3 skin windows; counting windows instead gives 8). Fewer rips than on his left, of similar size, except the open knee hole, which is the largest single opening on either leg. All on the front of the leg.")
r("     - a **large round fully open hole (about 70 px) exposing the pink-flushed kneecap**;",
  "     - a **large round fully open hole (about 70-76 px) exposing the pink-flushed kneecap**;")
r("- **His left leg (image-right): 5 clusters, about 7 openings.** These are smaller and more numerous, stacked down the front/outer thigh.",
  "- **His left leg (image-right): 5 clusters, 7 frayed openings** (ladder, small lens, lens, lens, wedge, knee lens, sliver). More numerous, stacked down the front/outer thigh to the knee; the upper-mid lens is the widest thigh opening on either leg.")

# ---- Boots
r("### Boots (identical pair)",
  "### Boots (matching pair, mirrored; small differences noted)")
r("glossy on the toe** with a bright specular hot spot (#B7B3B4). The hot spot is on the outer side of each toe.",
  "glossy on the toe**. A small near-white specular spot (core #F3E9E6) sits just above the middle of each round toe cap: slightly toward the outer side on his right boot (about 541, 2327), centred on the cap of his left boot (about 1107-1116, 2330).")
r("- **Shaft:** upright and slightly wider than the leg. The collar is rounded, padded and slightly flared, and the tongue shows at the top centre. Small dark round rivets sit at the top corners of the collar beside the lacing.",
  "- **Shaft:** upright and slightly wider than the leg (about 130 px at the collar against about 105 for the jeans at the ankle). The collar is rounded, padded and slightly flared, with the padded back collar rim standing higher behind the tongue. The tongue is a separate rounded panel rising above the eyestays almost to the collar rim. The eyestay panels have raised stitched edges beside the laces. Small round metal rivets sit at the top corners of the eyestays: **2 visible on his left boot** (one on each side of the lacing, about (1012, 2049) and (1083, 2039)); **1 visible on his right boot**, on its inner (image-right) side (about 635, 2041), none on its outer collar (hidden by the angle).")
r("- **Laces:** round black cord (#0E0D0E), tight criss-cross (about 8-9 crossings) up to the top. There are small dark eyelets, **about 8 per side** (partly hidden).",
  "- **Laces:** round black cord (#0E0D0E), tight criss-cross (about 8-9 crossings) up to the top. Only the **inner** eyelet column of each boot is visible; the laces and the outward turn hide the outer column. Visible: **about 7** small dark eyelets on his right boot's inner (image-right) column (y about 2140-2267) and **about 4** on his left boot's inner (image-left) column, in the lower lacing only (y about 2200-2267). The total per boot is unknown.")
r("- **Bows:** each boot has a bow at the top of the lacing just under the collar, with 2 loops and 2 hanging tails. The aglets are pale grey.",
  "- **Bows:** each boot has a bow at the top of the lacing, about 55-70 px below the collar top, with 2 loops and 2 hanging tails. The tails end in plain dark tips; **no pale aglets are drawn**.")
r("  - A **thick block heel** sits at the back, separated from the forefoot by an arch gap. It is taller than the front platform.",
  "  - A **thick block heel** sits at the back, separated from the forefoot by an arch gap. It is taller than the front platform. Because each boot is turned slightly outward, the heel shows on its **inner** side (image-right of his right boot, heel bottom at about y 2377; image-left of his left boot). The front sole bottoms out lower, at about y 2450.")
r("- **Width:** each boot is about 210 px at the toe, about twice the ankle width, for a heavy, chunky silhouette.",
  "- **Width:** each boot is about 205-210 px at the forefoot (x about 478-685 and 979-1184), about twice the ankle width, for a heavy, chunky silhouette. Collar top at about y 2000-2003, sole bottom at about y 2450.")

# ---- Proportions
r("| Figure height, hair tip to sole | 2376 (y 77 to 2453) |",
  "| Figure height, hair tip to sole | 2381 (y 72 to 2453) |")
r("| Head, estimated crown to chin | about 297 (with the hair spike: 420) |",
  "| Head, estimated crown to chin | about 297 (hair tip to chin: about 428) |")
r("| Shoulders (bi-deltoid) | about **440-448** |",
  "| Shoulders (bi-deltoid) | about **440-449** |")
r("| Hips (widest, y about 1285) | about **502** |",
  "| Hips (widest, y about 1285) | about **502-503** |")

# ---- Art style
r("  - Skin outlines are dark maroon-brown (#6C3C37), about 3-4 px on the silhouette, with thinner 1-2 px interior lines.",
  "  - Skin outlines are dark maroon-brown to near-black maroon (about #6C3C37 on thin lit arm lines, #1E0101 to #280407 on the jaw, waist and other main contours), about 3-4 px on the silhouette, with thinner 1-2 px interior lines.")
r("  - A thin pale halo sits outside the line against the background.",
  "  - A thin pale halo sits outside hard edges against the background (and around each piercing ball and the septum ring). It is probably an upscale/sharpen artefact rather than a drawn style choice (medium confidence): **do not prompt for it**.")

# ---- Palette
r("| Iris (lighter ring / rim) | #5B335A (#6A3B68 / #462747) |",
  "| Iris (mid / lower crescent / rim) | #5B335A / #613A67 to #6E3D6C / #462747 |")
r("| Sclera | #E8DBE0 |", "| Sclera | #E8DBE0 (#E2D5D9 to #EEE2E3) |")
r("| Eyeshadow (gloss / crease) | #DBA9B7 (#EFC9C8 / #B37578) |",
  "| Eyeshadow (gloss / crease / outer crease) | #DBA9B7 (#EFC9C8 / #B37578 / #985158) |\n| Under-eye shadow band | #A96460 to #B26D6C |")
r("| Freckles | #C07D78 |", "| Freckles | cores #A8625C (#A45B57 to #B77770), edges #C07D78 |")
r("| Face moles / body moles | #451817 / #935045 |", "| Face moles / body moles | #451817 and #572725 / #935045 |")
r("| Fly inner facing | #2A2129 to #3D3037 |", "| Fly inner facing | #241C23 to #2F232D |")
r("| Pubic hair | #351F1F |", "| Pubic hair | #351F1F (core #221516) |")
r("| Boot toe highlight | #B7B3B4 |", "| Boot toe highlight core | #F3E9E6 |")
r("| Skin line art | #6C3C37 |", "| Skin line art | #6C3C37 (thin lit lines) to #1E0101-#280407 (main contours) |")
r("| Crimson tip of the long strand | #8E2025 |", "| Crimson tip of the long strand | #8E2025 (lit #921E23) |")

# ---- Never drift
r("8. The brows are flat, low and dark, with no arch and no raised look.",
  "8. The brows are low, straight-edged and dark, angled down toward the nose (inner ends lowest and thickest), with no arch and no raised look.")
r("16. The eyebrow piercing is a **black** vertical barbell on **his left (image-right)** brow, outer third.",
  "16. The eyebrow piercing is a **black** vertical barbell on **his left (image-right)** brow, in the outer fifth just before the tail.")
r("17. **His left ear (image-right) has 3:** a dark gunmetal upper-helix ball,",
  "17. **His left ear (image-right) has 3:** a glossy black upper-helix ball,")
r("The top of that ear is under the black hair.",
  "The top of that ear is hidden by white side wisps and black fringe strands.")
r("37. The gloves are **black fingerless** with a thick folded wrist cuff and a short thumb tube. The fingers are almost fully bare.",
  "37. The gloves are **black fingerless** with a thick folded wrist cuff and a thumb sheath over the lower half of the thumb. The fingers are almost fully bare.")
r("40. The look is flat grey background, clean cel-shaded anime/cartoon line art with maroon skin outlines, and no floor shadow.",
  "40. The look is flat grey background, clean cel-shaded anime/cartoon line art with maroon skin outlines, and no floor shadow.\n41. His skin is **pale and fair with a pink undertone** (belly #E1BBB1, chest #E8BAB0), never tan or neutral.")

# ---- Ambiguities
r("- **His right ear:** the upper half is under the black hair, so more piercings could be hidden.",
  "- **His right ear:** the top quarter to third is under white wisps and black strands, so more piercings could be hidden.")
r("- **Dot on his left fly flap:** a buttonhole end or a small dark rivet.",
  "- **Dot on his left fly flap:** a buttonhole end or a small dark rivet.\n- **His right fly flap face:** whether the button-carrying face is the turned-out inner facing or the outer button tab drawn in a warmer tone cannot be determined.\n- **Hem mark at (741, 846):** a small vertical dash; a mole or a stray mark (medium confidence it is a mole).\n- **Right-sleeve corner speck (594, 730):** a highlight or, at most, a pinhole; not counted as an opening.\n- **Pale halo around edges:** probably an upscale/sharpen artefact (medium confidence).\n- **Bulge creases:** about 2 each side; the count on his left (image-right) is low confidence.")
r("  - boot eyelets (about 8 per side, partly hidden)\n  - lug notches\n  - skull teeth (about 4)\n",
  "  - boot eyelets (only the inner column shows: about 7 on his right boot, about 4 on his left; the total is unknown)\n  - lug notches\n")
r("- **Rip grouping:** grouping into clusters is an interpretation; the count of openings (about 7 per leg) is firmer.",
  "- **Rip grouping:** grouping into clusters is an interpretation; the count of frayed openings (6 on his right leg, 7 on his left) is firmer. Counting skin windows inside the right knee diamond would give 8 on his right.")

# ---- Resolved disagreements
r("The upper ear is hidden by black hair, so it is the highest visible piercing",
  "The upper ear is hidden by white wisps and black strands, so it is the highest visible piercing")
r("| His left ear upper piece | The lead said a black ball stud. Head said a dark gunmetal ball with a silver glint. | **A dark gunmetal ball with a silver specular glint** (m03). It reads darker than the hoops but metallic, not matte black. |",
  "| His left ear upper piece | The lead said a black ball stud. Head said a dark gunmetal ball with a silver glint. | **A glossy black ball (possibly very dark gunmetal) with a white glint** (m03; re-checked in verification: its core #150B0B matches the black studs). Same finish as the snake bites and brow balls. |")
r("| Moles | The lead listed only the 2 under his left eye. Upper and lower added body moles. | **12 moles in total:**",
  "| Moles | The lead listed only the 2 under his left eye. Upper and lower added body moles. | **11 moles in total:**")
r("| Rips per leg | The lead left the count open. | **His right leg: 3 clusters, about 7 openings, including the big open knee hole. His left leg: 5 clusters, about 7 openings, including the upper ladder rip** (m14, m15). |",
  "| Rips per leg | The lead left the count open. | **His right leg: 3 clusters, 6 frayed openings, including the big open knee hole (3 skin windows in the knee diamond). His left leg: 5 clusters, 7 frayed openings, including the upper ladder rip** (m14, m15; re-counted in verification). |")

bad = []
for old, new in R:
    n = t.count(old)
    if n != 1:
        bad.append((n, old[:90]))
        continue
    t = t.replace(old, new)
if bad:
    for b in bad: print('MISS', b)
    sys.exit(1)
open(P, 'w', encoding='utf-8').write(t)
print('applied', len(R))
