# ALREADY MERGED: H1a (04:23) and H1b (05:45) are in merges.log. This is a post-H29 follow-up, not a change to H1a or H1b.

# Request (post-H29 follow-up to H1a / H1b: serve.py, hands/safety.py): the `maker` and `makerPictures` switches, maker routes, start-page tiles

From: the lead, for the maker lane (MK = `rig2/life/MAKER_SPEC.md`; BUILD_ORDER tier 0 row 19, lead item L4; DECISIONS FG).
Files: `serve.py`, `hands/safety.py` (and `hands/caps.py` if the switch list lives there), the switch rows on the page
(`js/main.js`, `index.html`, H2's His hands group) and the start page's tiles (H8's space core).
Who takes it: the follow-up package after H29, before M4. The lead may instead fold the server half into H24 (the
`serve.py` lane's last slice 1 owner) if H24's scope allows; that is the lead's call, and nothing here depends on it.

Why (MK §3.15, §6.1 M4/M6, §7 H1a/H1b row):
- The owner turns the maker on and off like his other hands switches. **`maker`**: his sewing table and rack (under
  Hands). **`makerPictures`**: the printed route, which spends money. House switches, `=== 'on'`, missing = off; both
  default off until the owner turns them on (MK §3.15).
- M4's pages need routes with write tokens, like the Closet's and the workshop's (HS1 D1), and tiles on his start page.

What to do:
1. **Switches.** `maker` and `makerPictures` join the house switch list exactly as H1a added the hands switches:
   `default_house` (missing = off), `apply_house_patch`, the owner-only path, the page's `applyLocal`/`his:switch`
   (H2's pattern), `HOUSE_WORDS` lines for his facts ("[They turned on your sewing table.]"). `makerPictures` is a
   spending switch, so turning it on goes through the same pairing as the other away-from-safe changes.
2. **Routes** (all behind the paired page, the CSP-sandboxed `/space/` frames' write-token path, and the fence
   prefixes H1a/H1b wrote): `/api/tailor/*`, `/api/rack/*`, `/api/upkeep/*`. This package mounts them as stubs that
   answer 423 while `maker` is off, paused or held, and 501 otherwise; M4 and M9 (`hands/tailor.py`, `hands/upkeep.py`)
   fill them. `/api/tailor/print` also answers 423 while `makerPictures` is off.
3. **Tiles.** With `maker` on, his start page shows **Sewing table** and **Rack** tiles (H8's tile list); off, they're
   gone in the same tick (the frames close as on Hands off, HS1 §3.10).
4. Pause, Stop, and Hands off stop the maker pages, any bake in progress and any queued picture call (MK §1 item 2);
   the stubs already answer 423 then.

Test that shows it's done:
- `test_server.py`/H1a-style: both switches missing → off; the owner turns `maker` on; his own patch can't; turning
  `makerPictures` on from an unpaired page → 403 `pair`;
- each route prefix is fenced (the harness's `FENCED` prefix check covers it), 423 with `maker` off, paused or held;
  `/api/tailor/print` 423 with `makerPictures` off;
- browser: `maker` on → the two tiles appear; off → gone, any open maker frame closed in the same tick;
- the full suite stays green.

When it can land: after H29, before M4 (BUILD_ORDER row 31, about d11). Nothing in slice 1 waits on it.
