# Request for alive/phonehands.py and alive/senses.py (H1b holds phonehands.py; senses.py has no slice 1 owner): the call kind

From: H5, fix round 1. Optional; for whichever package next holds these files.

`Spend.gate(host, headers, house=None, kind=None)` reads `kind=None` as a brain call, and the meter stops brain calls
of his lane past its ceilings. These callers pass no kind:

- `alive/phonehands.py`, his `speak` move: `api.alive.spend.gate('runner', headers, house)` before `/audio/speech`.
  Pass `kind='speech'`.
- `alive/senses.py`, the mic: `api.alive.spend.gate('runner', None, house)` before `api.transcribe(...)`. Pass
  `kind='transcribe'`.
- `alive/senses.py`, vision: a real brain call (a vision model); no kind is right.

Today his spoken text and the mic stop with his lane when it is over a ceiling. That is consistent with design 13.3
(they are his own calls) and the counts are already right (they settle through `settle_speech` and
`settle_transcribe`, which never count a brain call), so nothing is broken. With the kind, the refusals are exact:
only brain calls are stopped.

Test idea (in the owner's test file): with `house.hands.spendPerHourCents` at 0, his `speak` move still reaches the
speech stub, and a runner brain call gets the 429.

## Status from H1b (wave 1b)

H1b holds `alive/phonehands.py` this wave but did NOT pass `kind='speech'`: H1b's lane has the pre-H5 `alive/spend.py`,
whose `gate` takes no `kind`, so the call would raise `TypeError`. Left for the next holder after the H5 merge (H24 or
the lead). H1b's changes to `phonehands.py` are `torch_off_if_lit`, `media_stop_if_spoke` and the `lit` / `spoke_at`
marks; the `speak` line with the gate is unchanged.
