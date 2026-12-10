# ALREADY MERGED: H5 (05:47) is in merges.log. This is a post-H29 follow-up, not a change to H5.

# Request (post-H29 follow-up to H5: hands/meter.py, hands/prices.json): price rows for the maker's picture calls

From: the lead, for the maker lane (MK = `rig2/life/MAKER_SPEC.md`; BUILD_ORDER tier 0 row 19, lead item L4; DECISIONS FG).
Files: `hands/prices.json`, `hands/meter.py` (H5 built them; H24 wires the meter into `_proxy`).
Who takes it: the follow-up package after H29, or M6 itself (BUILD_ORDER row 57), whichever comes first. Nothing
spends through it until slice 2's E1 exists and the owner turns `makerPictures` on (MK §3.4 C, §3.15).

Why (MK §1 items 3–4, §3.4 C, §3.13, §7 H5 row):
- The printed route makes garment-only pictures (a flat fabric swatch or graphic, never a person or a body) through
  `serve.py` and the meter only. Every call has to be counted at its real price, under his own lane's hourly breaker
  while it's on, and always under the owner's daily credit ceiling (EU), and never past the 5 USD balance floor.
- The meter prices text turns today; picture calls have no rows.

What to do:
1. **Rows in `hands/prices.json`** for:
   - picture generation, per picture, per model, as recorded from Venice's price list in `canon/TOOLS.md` §1 (from
     about $0.01 to $0.98 a picture, C);
   - the picture check (slice 2's E1 look at the returned picture, priced like his eyes' looks, HS2 §0; about half a
     cent, E);
   - background removal: not in the price list read, so the row is `null` and the meter records the real charge the
     response reports, marking it `measured: true`.
2. **`meter.py`**: picture calls are his own lane (`lane: 'own'`), kind `maker_picture`, `maker_check` or `maker_bg`,
   settled per call from the row (or the reported charge); they count toward the same hourly cents, daily cents and
   balance floor as his text calls. `snapshot()` lists maker spend separately so the owner sees it on the meter.
3. Nothing else changes: no new ceiling, no new switch here (the `makerPictures` switch is in
   `H1a_H1b_maker_switches.md`).

Test that shows it's done (`tests/unit/hands/test_meter.py`, H5's file):
- a `maker_picture` call is settled at its row's price and appears under maker spend in `snapshot()`;
- a `maker_bg` call with no row is settled at the reported charge and marked `measured`;
- with the breaker on, his picture calls stop at the hourly cents with his text calls; with it off they don't;
- the daily ceiling and the balance floor stop picture calls whatever the breaker says;
- the existing meter tests are unchanged.

When it can land: after H29, any time before M6 (after slice 2's E1, about d20–28).
