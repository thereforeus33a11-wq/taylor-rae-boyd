# Request for the Phase 2 builder (trb_p2/android, package app.taylor): his secrets

From: the secret design (scratchpad/secret/SECRET_SPEC.md §2.2, §7, §8). **Send as its own round once the Phase 2 fix
round in progress is verified** (FIX3's `PageHost.detach` rewrite has landed; FIX5 and later rounds still move
`PageHost.kt`), never folded into a fix round. Places below are named by function; line numbers are from fd9982a and
will have moved.

The owner can give him a secret that no window of the app shows. It lives only in serve.py's data/secret/ and his
brain requests; the page never holds it. Native needs no new feature. Please:

1. `page/PageHost.kt`: set the WebView to `importantForAutofill = View.IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS`,
   so the Android autofill service is never asked to save what the owner types into the whisper or Settings fields.
2. `page/PageHost.kt:90`: override `WebChromeClient.onConsoleMessage` to return true without logging (review item
   safety-13), so nothing the page prints reaches logcat.
3. `assist/AssistText.kt` `walk`: skip a node whose `inputType` has a password variation
   (`TYPE_TEXT_VARIATION_PASSWORD`, `TYPE_TEXT_VARIATION_WEB_PASSWORD`, `TYPE_NUMBER_VARIATION_PASSWORD`) or whose
   `HtmlInfo` is an `input` with `type=password` or `autocomplete=one-time-code`. WebView may not fill `inputType` in
   the assist structure, so `AssistTextTest` builds its case from a real WebView `ViewStructure` (Robolectric or an
   instrumented test), not a hand-made node.
4. `hands/HandsService.kt`: when his hands read screen text, skip nodes with `isPassword` the same way.
5. `page/PageBridge.kt`: do not add a secret path; `ownerSays` must never carry one. The whisper and Settings use the
   WebView's own pairing (its own cookie jar) and serve.py's routes.
6. Pairing the WebView is a setup step. His turns from an unpaired page carry only a wordless line ("you hold N
   secrets … their words aren't with you on this screen"), not his secrets, so the app's first-run setup, where it walks
   the owner through its grants, adds one step that opens the page's own existing pairing flow in the WebView (no new
   native pairing, no bridge call). BUILD.md's device checks gain one: "the page in the app is paired: Settings > His
   secrets shows Give, not 'Pair this page…'". Until then the check reads "waiting for the owner", as check 6 does
   (PHASE2_REVIEW.md spec-04).
7. Keep `allowBackup=false` and the data extraction rules as they are. MediaGate is not touched.
8. The manual device check in SECRET_SPEC §8 runs in this WebView too: no save prompt, nothing in the autofill
   service.
No Log/println of page text anywhere (as today, PHASE2_REVIEW.md:263-267).
