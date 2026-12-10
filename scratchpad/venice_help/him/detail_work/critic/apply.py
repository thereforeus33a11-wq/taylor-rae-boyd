P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/HIM_DETAILS.md'
s=open(P,encoding='utf-8').read()
edits=[]
def rep(old,new):
    global s
    n=s.count(old)
    assert n==1, (n, old[:80])
    s=s.replace(old,new)
    edits.append(old[:60])

# --- Hair ---
rep("- **White centre lock:** a broad C-curved white lock",
"- **Hair shine (added by critic):** a short row of 5-6 tiny pale-pink vertical shine ticks (each about 2 x 8-10 px) sits on the white centre lock at about x 828-862, y 215-240, the classic anime shine band. It is subtle; there is no shine band on the black panel (only its faint grey gloss lines).\n- **White centre lock:** a broad C-curved white lock")
rep("then past the jaw and down the side of his neck. It is white down to about chin/choker level (the crimson starts at about y 500)",
"then past the jaw and down beside his neck. **It hangs free in the air** (added by critic): at choker height it is at x about 937-948, about 40 px outside the end of the choker (choker ends at x 899), in front of the shadowed nape-hair tips, and it never touches the neck or the choker. It is white down to about chin/choker level (the crimson starts at about y 500-510, level with the top of the choker)")
rep("The red tip curls slightly outward (image-right) and ends at the top of his left shoulder/collarbone (about 965-968, 595-598).",
"The red tip curls slightly outward (image-right) and ends at the top of his left shoulder/collarbone (about 965-968, 595-598). Only its last about 45 px (from about y 550, where it crosses the shoulder outline) lies on the skin (added by critic).")
rep("No shaved texture is drawn, so this is not a confirmed undercut.",
"No shaved texture is drawn, so this is not a confirmed undercut.\n- **Nape tips behind the jaw (added by critic):** on both sides, below the ear and behind the jaw line, the back hair shows as 2-3 sharp downward points **in shadow**: a dull mauve-grey (#79696F to #806E73), clearly darker than the lit white hair, against the grey background. On his right (image-left) they hang to about y 508-517; on his left (image-right) to about y 484-504 (higher because of the head roll). Draw them grey-mauve, not white.")

# --- Face landmarks ---
rep("- **Shape:** soft heart/inverted triangle, widest at the cheekbones and narrowing to a small pointed V chin. The jaw is smooth, without hard angles. The features are soft and androgynous.",
"- **Shape:** soft heart/inverted triangle, widest at the cheekbones and narrowing to a small pointed V chin. The jaw is smooth, without hard angles. The features are soft and androgynous.\n- **Vertical landmarks (added by critic, px y, measured at the face centre):** estimated skull top about 204; his left brow inner head 336; eye line about 363-381 (pupils 363 his left, 375 his right); nose-tip glint 432; mouth line about 457; snake bites about 469-472; chin bottom about 501; choker top about 507. So the eye line sits at about 0.56 of the head height down from the skull top, eye-to-nose-tip about 63 px, nose-tip-to-mouth about 25 px, mouth-to-chin about 44 px: a short lower face with the features clustered low and close together (doll-like), which is a big part of his look.")

# --- Brows / eyes ---
rep("His right brow shows only a short flat piece under the black fringe.",
"His right brow shows only a short flat piece under the black fringe: about 30 px of it (x about 757-787, y about 330-339, about 7 px thick) shows through a triangular gap between two black strands, sloping very slightly down toward the nose like his left brow (added by critic).")
rep("  - **Sclera:** slightly pink-tinted white (#E8DBE0, range #E2D5D9 to #EEE2E3).",
"  - **Sclera:** slightly pink-tinted white (#E8DBE0, range #E2D5D9 to #EEE2E3).\n  - **Sclera shading (added by critic):** the top of each eye-white carries a grey-mauve **lid-shadow band** (#9E9298 to #B4A9AE) under the upper lid, grading down to near-white (#E8DFE0 to #FBF3F3) at the lower rim. Do not draw flat white eyes.\n  - **Eye tilt (added by critic):** the outer corners sit higher than the inner corners. Measured corners: his right eye outer (738, 378) / inner (798, 381); his left eye inner (871, 372) / outer (933, 358). After removing the 6 deg head roll both eyes tilt up toward the outside by about 7-9 deg: a slight upturned cat-eye shape even before the liner wing.")
rep("On his left the wing almost touches the white strand. On his right the wing goes partly under the hair.",
"On his left the wing almost touches the white strand. On his right the wing goes partly under the hair. (Added by critic:) the visible wing on his left runs about 30 px from the outer corner (about 937, 362) to a needle-sharp tip (about 961, 342), rising about 40 deg in the image (about 34 deg once the roll is removed). It is a single wing: there is no lower-lid wing or second line, and 2-3 tiny lash flicks poke up from the top of the liner near its outer end.")

# --- Skin outlines contradiction ---
rep("#1E0101 to #421414 on the jaw, waist and other main contours.",
"#1E0101 to #3D0F0B on the jaw, waist and other main contours (median about #240A08; harmonised with the Art style and Palette sections by the critic).")
rep("#1E0101 to #280407 on the jaw, waist and other main contours), about 3-4 px",
"#1E0101 to #3D0F0B, median about #240A08, on the jaw, waist and other main contours), about 3-4 px")
rep("| Skin line art | #6C3C37 (thin lit lines) to #1E0101-#280407 (main contours) |",
"| Skin line art | #6C3C37 (thin lit lines) to #1E0101-#3D0F0B (main contours, median #240A08) |")

# --- Skin highlights / creases ---
rep("  - A thin pale rim just inside the outline along his right (image-left) shoulder and arm.",
"  - A thin pale rim just inside the outline along his right (image-left) shoulder and arm.\n- **Front armpit crease (added by critic):** 2 short, thin pink-brown strokes on the bare skin just above the neckline on his left (image-right), at about (976-993, 630-655), where the chest meets the front of the shoulder. They are body crease lines, not a strap, scar or mark. The matching spot on his right is under the shirt.")

# --- Piercings: hoop rendering ---
rep("| 6 | Mid helix | **his left (image-right)** | small hoop | polished silver | through the outer rim, below #5, hugging the edge |",
"| 6 | Mid helix | **his left (image-right)** | small hoop, seen nearly edge-on as a short thick curved bar (about 17 x 14 px) | polished silver drawn as dark chrome | through the outer rim, below #5, at about (988-1005, 380-394); it wraps over the rim and sticks out about 7 px past the ear outline, angled down and outward (corrected by critic: not flush against the edge) |")
rep("There are no nostril, bridge, tongue, cheek or nipple piercings visible.",
"There are no nostril, bridge, tongue, cheek or nipple piercings visible.\n\n**How the silver is drawn (added by critic):** every silver piece is high-contrast chrome: a black outline, mostly dark grey reflections and one bright near-white highlight stripe. The **ear hoops read darkest**, close to gunmetal at a glance (body medians about #2B2221 to #7B7173), the septum ring and the navel skull read brighter silver. The **lobe hoops are thick-gauge**: the tube is about 5-6 px, roughly 1/3 of the ring's diameter, and each ring shows as an upright oval about 16 x 23 px. His right rim hoop (#8) is also seen edge-on, as a short thick banded ring (about 13 x 13 px, at about 686-699, 406-419) straddling the rim, half on the ear and half past the outline. The small dark dashes inside the helix fold of his left ear (about 992, 372 and 969, 410) are line art, **not** extra piercing holes.")

# --- Nails ---
rep("- **Nails:** **black** (#130A0A), long **pointed almond/claw** shape, glossy (a tiny highlight on the thumbnail). The thumbnails show in profile, long and pointed.",
"- **Nails:** **black** (#130A0A), long **pointed almond/claw** shape, glossy (a tiny highlight on the thumbnail). The thumbnails show in profile, long and pointed.\n  - **Length calibration (added by critic):** the thumbnail is about 27 px long (about half the bare thumb) and its point reaches only about 6-8 px past the thumb pad. Because the palms face the viewer, the finger nails show only as small black pointed caps (about 8-10 px wide) peeking about 4-8 px past each fingertip (fingers are about 22-25 px wide). So they are medium-long and pointed, not long talons.")

# --- Print letterforms ---
rep("The final E's bottom bar sweeps up into a tail.",
"The final E's bottom bar sweeps up into a tail. (Added by critic:) the bars of both Es are slanted strokes, not horizontal; the R has a small angular bowl and a doubled stroke on its upper stem; the A is a tall narrow pointed A with its crossbar below the middle; letter heights and baselines are uneven, and many strokes overshoot their joins.")

# --- Belly flanks ---
rep("Below the navel it is only very gently rounded.",
"Below the navel it is only very gently rounded. (Added by critic:) a soft vertical form-shadow band (about 30-40 px wide, #D2A89D family) runs down each flank from the hem to the hips, so the bare waist reads rounded, not flat-lit.")

# --- Bulge contour ---
rep("  - A soft grey sheen sits on its upper half on his left (image-right side), and a darker contour runs along its lower image-left edge.",
"  - A soft grey sheen sits on its upper half on his left (image-right side), and a darker contour runs along its lower image-left edge.\n  - (Added by critic:) its outline is a soft dark **U-shaped crease** around both sides and the bottom (clearest on his right, image-left; softer on his left), not a hard drawn line. The bottom of the U sits just above the small thigh gap, at about y 1292.")

# --- Boots bows ---
rep("- **Bows:** each boot has a bow at the top of the lacing, about 55-70 px below the collar top, with 2 loops and 2 hanging tails. The tails end in plain dark tips; **no pale aglets are drawn**.",
"- **Bows:** each boot has a bow at the top of the lacing, about 55-70 px below the collar top, with 2 loops and 2 hanging tails. The tails end in plain dark tips; **no pale aglets are drawn**.\n  - **Bow size (added by critic):** the bows are big and floppy. Knots at about (593, 2065) on his right boot and (1058, 2071) on his left. The loops spread about 107-114 px across (about 80-85% of the 130 px shaft width), one loop drooping to each side; the loops hang about 50-60 px and the tails about 75-80 px below the knot, over the upper lacing.")

# --- Never drift fixes ---
rep("41. His skin is **pale and fair with a pink undertone** (belly #E1BBB1, chest #E8BAB0), never tan or neutral.",
"41. His skin is **pale and fair with a pink undertone** (lit skin #E1B9B0 to #E8C1B9, matching the Skin section; harmonised by critic), never tan or neutral.")
rep("38. The nails are **black**, long and pointed almond/claw-shaped, on every finger.",
"38. The nails are **black**, long and pointed almond/claw-shaped, on every finger (medium-long in practice: the points reach only about 4-8 px past the fingertips; added by critic).")

open(P,'w',encoding='utf-8').write(s)
print(len(edits),'edits applied')
