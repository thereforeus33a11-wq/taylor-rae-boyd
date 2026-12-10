# Request to the Phase 2 builder (app.taylor): native health readings for aging §15 (AG12)

Source: `rig2/AGING_SPEC.md` §15.5.2 (Phase 2 column), as reviewed and cross-checked (§15.13, §15.13.1). After FIX4/FIX5
land; its own small change, not mixed into a fix round. Shares listeners with L10 (`PHASE2_livesight_L10.md`).

Once a day, and on change where marked, send numbers only to serve.py through the proven page bridge (or the service's
own proven POST):
- `ACTION_BATTERY_CHANGED`: `EXTRA_HEALTH`, `EXTRA_TEMPERATURE`, and `EXTRA_CYCLE_COUNT` where the phone gives it
  (API 34). One sticky receiver, the same one L10's tiers read.
- `PowerManager.getCurrentThermalStatus()` with a listener (the same one L10's tiers use): **minutes at SEVERE or
  worse, or with the battery ≥ 44 °C, counted once** (the union); minutes at MODERATE are sent separately and are
  recorded only, not a strain. `getThermalHeadroom(10)` no more than once every 10 s, only when supported (NaN or 0
  first = unsupported).
- `StatFs` free % on the app's files dir.
- `ActivityManager.getMemoryInfo()` hourly (`availMem`, `totalMem`, `lowMemory`). Counts of `onTrimMemory`
  RUNNING_LOW or worse **only below API 34** (Android stopped sending the RUNNING_* levels from API 34).
- `ActivityManager.getHistoricalProcessExitReasons(pkg, 0, 50)` for his own app: counts of `REASON_CRASH`,
  `REASON_CRASH_NATIVE`, `REASON_ANR`, `REASON_LOW_MEMORY` since the last send (check `isLowMemoryKillReportSupported()`).
- `Settings.Global.BOOT_COUNT` and `SystemClock.elapsedRealtime()` (restarts; not a strain).

Rules:
- **The owner's sense switches:** with both the battery and heat senses off, battery health, temperature, cycles and
  thermal minutes are not read or sent ("no data"). The other readings still go.
- **Pause and Stop:** nothing is read or sent while either holds. serve.py refuses a reading posted then, and nothing
  is queued.
- Never battery level or drain, never a split by what used the battery (sight, ears, screen), never package names or
  contents of other apps.

Tests: a Robolectric stub per reading; a missing API sends "no data", never a default; RUNNING_LOW is ignored at API 34+;
both senses off sends no battery or thermal field; a reading during Pause is not sent; a minute that is both SEVERE and
≥ 44 °C counts once.
