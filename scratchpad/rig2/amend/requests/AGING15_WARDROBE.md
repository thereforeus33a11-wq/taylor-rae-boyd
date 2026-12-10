# Request to wardrobe v2 (canon/WARDROBE_V2.md; js/wardrobe2.js, js/appearance.js, js/look.js after WD1): aging §15

Source: `rig2/AGING_SPEC.md` §15.2 and §15.7, as reviewed and cross-checked. Order of owners as WARDROBE_V2 §6.6: AG11
builds these after WD1 installs.

W1. The reserved `wear` field becomes the nail state of AGING §15.2.1, per side and per nail: `len`, `shape` (incl.
    `broken`), `brk`, `polish {on, color, top, paintedAt, gap, wear}`, filed and trimmed times. `valid()` and
    `look_valid` accept it. Growth is computed lazily from `at`; wear grows only with his recorded hand use (no record,
    no wear).
W2. Care acts beside `dress`: `nails: trim` (never longer than now, never under 1 mm free edge), `nails: file SHAPE`,
    `nails: remove polish` (the existing off steps), `nails: paint COLOR [top coat]` (the on steps; resets gap and wear),
    `nails: top coat`. Trim and file are not garment steps. MAKER L8's tips and nail art are layers on the nail plates
    with the same gap and wear; tips never change `len`.
W3. The minor hold is unchanged (WARDROBE_V2: "the minor hold stays exactly as it is"). `nails_black` and
    `toenails_black` are usual items, so his acts that take polish off stay refused under the hold. Wear is not an act:
    it keeps counting, and a side worn bare goes off when the hold ends.
W4. Fit follows the depots: tight garments (skinny jeans, bandeau, belts) read their bands' flesh from `condition()`'s
    depots (BODY_LIFE `fit.js`), so a thighs-only gain tightens the thighs of the skinny jeans and not the waist.
W5. Feet: `footLength` (+4 mm by 60) and `forefootWidth` ride the foot piece; socks and boots ride with them.
W6. New polish colours are new owned items (WARDROBE_V2 §7), his to get.
