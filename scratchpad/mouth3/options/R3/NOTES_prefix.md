# R3: Bitchy sneer (ref 09, a touch of 06)

The upper lip arches up off the upper teeth on his left side, with one sharp canine and a dark wedge at that end. His right half is pressed flat into a dark pinch at the corner.

- **File:** `front.png` (1664 x 2496). It is the closed-fly front with only the mouth area changed. The head is not levelled.
- **Compare:** `mouth_4x.png` shows the current mouth on the left and this option on the right, at 4x.

## Method
Painted by hand. **No image-model calls, $0.**

1. **Clean skin.** His old lips and both bites were lifted out and refilled with smooth skin, plus a grain that matches his skin (sd 1.55).
2. **Lip fills.** These are his own lip pixels, remapped column by column into the new lip shapes and softened slightly. That keeps his upper and lower lip colours and soft gradient, with no lipstick. A 1-2 row highlight is repainted under the line in the centre.
3. **Rims and shadow.** The pale rim above the upper lip, the light rim under the lower lip, and the soft pink shadow under it were repainted along the new edges.
4. **Painting resolution.** Teeth, interior, line, hooks and creases were painted as vectors at 8x and area-averaged down to 1x.
5. **Teeth.** One soft off-white band, coloured from his eye whites: body #E8DCE0, lightest #EDE4E7 in the middle, #CBBCC1 toward the ends, and a #D6C8CC row under the upper lip.
   - Clenched teeth get a broken #CDBFC3 bite hairline at 40-50%.
   - Canines are small light points.
   - **No tooth has an outline**, and there is no dark line under the teeth. Only a soft #975455 transition at about 32% sits where the lower lip parts.
6. **Lip line.** His line style: pale tips, two dark #3D0000 strokes toward the corners, and a #A85A5A mid-tone centre, with a soft #975455 anti-alias edge.
   - Over the teeth the centre darkens a little, so the teeth sit under a real line.
   - The tips curl up and out about 1.5 px (refs 02, 03, 08).
7. **Bites.** The black ball studs were cut out with their pale halos and moved by whole pixels:
   - his right [-5, 0] → [818.2, 471.8]
   - his left [15, -3] → [871.8, 466.0]
8. **Composite.** Everything was composited inside a mask: the new lips dilated 6 px, plus the old lips, the bite discs and the creases, with a 1 px feather.
   - The mask is clamped below y 446 under the septum ring, at x 796-896, and 4 px clear of the jaw and chin outline.
   - Outside the mask the original pixels are pasted back exactly.

## Geometry
- **Plan:** STUDY.md §4 and measure/plan_geometry.json.
- **Corners:** CR (813, 462.2) and CL (877, 449.0). Width 64 px planned, 63 px measured by the lip-colour threshold (the anti-aliased tips fall under it).
- **Corner height above the level line:** 0.04 px on his right and 6.52 px on his left.
- **Top of the upper lip under the ring:** y 450. The limit is at least 449.3.
- **Bottom of the lower lip:** y 470. The limit is at most 472.
- **Change from the plan:** The sneer arch was strengthened so it reads as a sneer and not a second smirk. ul_bot rises up to 1.0 px over x 848-871 (peak 452.2 at x 863, was 453.2), and upper_top rises up to 0.8 px over x 852-868, so the upper lip keeps its thickness; under the ring it stays at y 449.47 or lower down the face, inside the 449.3 limit. The opening is now at most 5.1 px (was 4.1). A dark wedge was added at the lifted end (x 871.5-877), as in ref 09. The corners and width are unchanged.
- **Tuning values:** `tools/tune.json` → `R3`.

## Checks
- **Pixels changed:** 1664, all inside x 812-880, y 445-478.
  - Jaw and chin outline pixels changed: **0**.
  - Pixels changed under the ring above y 446: **0**.
- **Lip core colours against his current lips:**
  - upper #C47372 vs #C37372, ΔE 1.0
  - lower #D88989 vs #D88B8B, ΔE 1.62
  - skin just above the lip, against the same pixels before: ΔE 0.0
- **Looked at:** 1x, 4x, the 2x face and the full-body thumbnail (work/lineup.jpg). No seams, halos, smudges, tile teeth or ghost of the old lips. The only asymmetry is the planned smirk side.
- **Spend:** $0. No image-model calls were made.
