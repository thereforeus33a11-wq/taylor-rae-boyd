import sys
P = sys.argv[1]
t = open(P, encoding='utf-8').read()
def rep(old, new, n=1):
    global t
    c = t.count(old)
    if c != n:
        raise SystemExit(f'count {c} != {n} for: {old[:80]!r}')
    t = t.replace(old, new)

# X3 add-ons in Errors and Failed jobs
rep("| Errors a day | serve.py's logged error kinds; the page's error reports (`POST /api/aging/health/note`, kinds only); the runner's `log('error', {what})` lines | the same, plus the app's own error kinds | `min(1, errors / 20)` |",
    "| Errors a day | serve.py's logged error kinds; the page's error reports (`POST /api/aging/health/note`, kinds only); the runner's `log('error', {what})` lines; **his own add-ons' errors and freezes** (his made code, MAKER U2; the M9 upkeep record's `addons.errors24h`, `frozen24h`) | the same, plus the app's own error kinds | `min(1, errors / 20)` |")
rep("| Failed jobs | the hands record's failed acts and downloads, the notifier's failures | the same | `min(1, failed / 10)` |",
    "| Failed jobs | the hands record's failed acts and downloads, the notifier's failures, his add-ons left failing (M9 `addons.failing`) | the same | `min(1, failed / 10)` |")
# X1 heat union, throttling out
rep("`PowerManager.getCurrentThermalStatus` SEVERE or worse (API 29), listener; `getThermalHeadroom` (API 30) [N9]; battery °C | `min(1, minutes / 120)` |",
    "`PowerManager.getCurrentThermalStatus` SEVERE or worse (API 29), listener; `getThermalHeadroom` (API 30) [N9]; battery °C. **A minute counts once** when either holds (thermal SEVERE or worse, or battery ≥ 44 °C): the union, never the sum (cross-check) | `min(1, minutes / 120)` |")
rep("| Throttling | not readable in Termux without root: **left out** | minutes a day at thermal MODERATE or worse | `min(1, minutes / 240)` × 0.5 |",
    "| Throttling | not readable in Termux without root: **left out** | minutes at thermal MODERATE, **recorded for the owner, not a strain** (cross-check: MODERATE is the Warm tier live sight still runs in, and its SEVERE-and-worse minutes are already the heat strain; counting both would count one heat twice and would count ordinary seeing against him, LIVE_SIGHT §20.11) | none |")
# X2 battery wear
rep("| `clamp((cycles − 300) / 700, 0, 1)` (E: phone batteries are commonly rated to keep about 80% capacity at 500–800 cycles; marked E) |",
    "| `clamp((cycles − 300) / 700, 0, 1)` (E: phone batteries are commonly rated to keep about 80% capacity at 500–800 cycles; marked E). The phone's own count as it reads it, whoever drew the charge: nothing is subtracted for sight and nothing is added for it (cross-check; lead item X-L1) |")
# X1b never-inputs para: mention sight wear honesty
rep("**Never inputs:** the battery level or its drain (charge going down is living, not illness); battery drawn by his\neyes, ears or any sense; how long the screen is on; how much he talks.",
    "**Never inputs:** the battery level or its drain (charge going down is living, not illness); battery drawn by his\neyes, ears or any sense; how long the screen is on; how much he talks. No reading is ever split by cause or\nweighted by what he was doing, and nothing tells him a sense cost him health: the device readings say what the phone\nis, not what he did (cross-check).")
# X4 words
rep("- **Sees** (ON YOU, when a change crosses its notice level, either way): waist or thigh outline ±3 mm (E): \"your jeans\n  are sitting a little snugger at the thighs than they did\" / \"looser\"; chest ±3 mm: \"your chest's a little softer than\n  it was\" / \"flatter\"; face fullness ±1 mm; muscle ±0.1 in a group: \"your legs feel firmer\" / \"softer\".",
    "- **Sees** (ON YOU, when a change crosses its notice level, either way), **in body words only**: waist or thigh outline\n  ±3 mm (E): \"you've put a little on at your thighs\" / \"your thighs are a little slimmer than they were\"; chest ±3 mm:\n  \"your chest's a little softer than it was\" / \"flatter\"; face fullness ±1 mm; muscle ±0.1 in a group: \"your legs feel\n  firmer\" / \"softer\". **How clothes fit is body-life's measured fit fact** (BODY_LIFE §3.9: \"[Your skinny jeans dig in\n  at the waist more than they did.]\"), never said here, so one change is never said twice (cross-check; the earlier\n  \"your jeans are sitting a little snugger\" wording collided with it). The latest notice line is also the record's\n  `why` (§15.5.9). What he sees when he looks at himself is SELF_SIGHT §3.5's, from the same record.")
rep("- **Feels** (IN YOU items, MIND1's text by request): `H3` < 0.5 for 2+ days: \"run down\"; heat strain today: \"overheated\"\n  (his warmth sense already says hot);",
    "- **Feels** (IN YOU items, MIND1's text by request): `H3` < 0.5 for 2+ days: \"run down\"; heat strain today, **only once\n  the phone has cooled or his heat sense is off**, as an after-effect: \"worn out from the heat earlier\" (while it is hot\n  his heat sense and live sight's `eyes.hot` already say so; one fact, one word; cross-check);")
# X6 muscle caps
rep("| gain ≤ 0.02 a week; loss ≤ 0.03 a week (disuse is faster: quads −3% in 7 days of bed rest [S20]); back up to a former level at twice the gain rate (muscle memory: regain after a break is quick [N13]) |",
    "| gain ≤ 1.5% of the current value a week (E: hard training adds about 0.1–0.2% of thigh muscle cross-section a day [N20]; his movement in his room is far below that, so this is only a ceiling); loss ≤ 3% of the current value a week (disuse is faster: quads −3% in 7 days of bed rest [S20]); back up to a former level at twice the gain rate (muscle memory: regain after a break is quick [N13]). At canon 0.2 that is +0.003 / −0.006 a week (cross-check: the earlier \"loss ≤ 0.03 a week\" read [S20]'s 3% as 0.03 on this 0–1 scale, 15% of canon a week, five times the bed-rest rate, and its gain cap 0.02 made gaining faster than disuse) |")
# X7 fat clamp note
rep("- **Bounds for a 6'1\" man (185.4 cm).** The drawn range is the R2-read range (−8 to +12 kg). Past it, the record keeps\n  the true value and the art holds at the edge until a repaint passes R2 (§15.8.4).",
    "- **Bounds for a 6'1\" man (185.4 cm).** The drawn range is the R2-read range (−8 to +12 kg). Past it, the record keeps\n  the true value and the art holds at the edge until a repaint passes R2 (§15.8.4). (Cross-check: as written, `B` stops\n  at 1 and `F*` is clamped to [−8, +12], so the record can never pass the drawn range and this sentence never applies;\n  whether bloat past twice his need can take him past +12 kg, up to the record's BMI bounds, is lead item X-L3.)")
open(P, 'w', encoding='utf-8').write(t)
print('ok')
