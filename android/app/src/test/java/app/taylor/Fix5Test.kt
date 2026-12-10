package app.taylor

import android.content.Context
import android.net.Uri
import android.os.Looper
import android.os.SystemClock
import android.webkit.PermissionRequest
import android.webkit.ValueCallback
import android.webkit.WebView
import androidx.test.core.app.ApplicationProvider
import app.taylor.gate.GateInputs
import app.taylor.host.HostChannel
import app.taylor.page.FirstRun
import app.taylor.page.LinkProof
import app.taylor.page.PageBridge
import app.taylor.page.PageHost
import app.taylor.page.Probe
import app.taylor.page.ServeLink
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import java.time.Duration

/** The lead's fifth review round (FIX5): recovery, the commit timeout, the dead-link window, own UI, pairing limits. */
@RunWith(RobolectricTestRunner::class)
class Fix5Test {
    private val ctx: Context = ApplicationProvider.getApplicationContext()
    private fun idle(ms: Long) = shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms))

    private var serve = Probe.PROVEN
    private val probeTimes = mutableListOf<Long>()
    private var onDead: (() -> Unit)? = null

    private fun host() = PageHost(ctx,
        make = { c -> object : WebView(c) {
            override fun evaluateJavascript(script: String, resultCallback: ValueCallback<String>?) { resultCallback?.onReceiveValue(PageBridge.OK) }
        } },
        probe = { done -> probeTimes += SystemClock.uptimeMillis(); done(serve) },
        keepAlive = { dead -> onDead = dead; AutoCloseable { } })

    private fun commit(h: PageHost) {
        assertNull(h.intercept(Uri.parse(PageHost.PAGE_URL), true, false))
        h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
    }
    private fun provenPage() = host().also { it.webView(); commit(it); assertTrue(it.proven) }
    private fun waitForLoad(h: PageHost, n: Int) { repeat(120) { if (h.loads < n) idle(1_000) }; assertEquals(n, h.loads) }

    @Before fun clean() {
        Taylor.stopped = false; Taylor.mediaOkThisProcess = true; Taylor.host = HostChannel.Unpaired
        Taylor.gate.update(GateInputs.SAFE); Taylor.facts.clear(); Taylor.dropPage(); Taylor.serviceUp = false
    }
    @After fun after() { clean(); Taylor.mediaOkThisProcess = false; Taylor.pageFactory = { PageHost(it) } }

    // --- F1: unloaded for safety reconnects by itself; the owner's unload doesn't ---

    @Test fun keepAliveDeathRecoversWithNoOwnerTouch() {
        val h = provenPage()
        onDead!!.invoke(); idle(0)
        assertTrue(h.unloaded); assertFalse(h.blanked); assertFalse(h.proven)
        waitForLoad(h, 2)
        commit(h)
        assertTrue(h.proven); assertFalse(h.unloaded)
    }

    @Test fun aFailedTenSecondReproofRecovers() {
        val h = provenPage()
        serve = Probe.UNPROVEN
        idle(PageHost.REPROVE_MS)
        assertTrue(h.unloaded)
        serve = Probe.PROVEN
        waitForLoad(h, 2); commit(h)
        assertTrue(h.proven)
    }

    @Test fun aFailedGrantReproofRecoversAndTheOldDocumentGetsNoGrant() {
        val h = provenPage()
        serve = Probe.DOWN
        val out = mutableListOf<String>()
        h.permissionRequested(object : PermissionRequest() {
            override fun getOrigin() = Uri.parse("http://127.0.0.1:8765/")
            override fun getResources() = arrayOf(RESOURCE_AUDIO_CAPTURE)
            override fun grant(resources: Array<out String>) { out += "grant" }
            override fun deny() { out += "deny" }
        })
        assertTrue(h.unloaded)
        serve = Probe.PROVEN
        waitForLoad(h, 2); commit(h)
        assertTrue(h.proven)
        assertEquals("the old document's request was only denied", listOf("deny"), out)
    }

    @Test fun theOwnersStopStaysBlank() {
        val h = provenPage()
        h.hardStop()                                       // Stop, Pause or lock
        idle(120_000)
        assertTrue(h.blanked); assertFalse(h.unloaded); assertEquals(1, h.loads)
        h.unloadForSafety("late keep-alive")               // a late safety unload doesn't start retries over it
        idle(120_000)
        assertEquals(1, h.loads)
    }

    @Test fun backoffCapsAtThirtySeconds() {
        serve = Probe.DOWN
        val h = host(); h.webView()
        idle(300_000)
        val gaps = probeTimes.zipWithNext { a, b -> b - a }
        assertEquals(listOf(1_000L, 2_000L, 4_000L, 8_000L, 16_000L, 30_000L, 30_000L), gaps.take(7))
        assertTrue(gaps.all { it <= 30_000L })
        // Try now: at once, and the backoff starts over
        val before = probeTimes.size
        h.tryNow()
        assertEquals(before + 1, probeTimes.size)
        idle(1_000); assertEquals(before + 2, probeTimes.size)
    }

    @Test fun theAppShowsTheWayBackOrTryNow() {
        ServeLink.prefsStore(ctx).key = ByteArray(32)     // paired
        try {
            Taylor.pageFactory = { host() }
            val ctl = Robolectric.buildActivity(MainActivity::class.java).setup()
            val act = ctl.get()
            act.showPage()
            val p = Taylor.page!!
            commit(p)
            act.updateBack()
            assertFalse(act.backShown); assertFalse(act.tryNowShown)
            p.unloadForSafety("test"); act.updateBack()
            assertFalse("unloaded for safety: no Bring him back", act.backShown)
            assertTrue(act.tryNowShown)
            Taylor.stop("lock"); act.updateBack()
            assertTrue(act.backShown); assertFalse(act.tryNowShown)
            ctl.pause().stop().destroy()
        } finally { ServeLink.prefsStore(ctx).key = null }
    }

    // --- F2: a proven load that never commits is retried ---

    @Test fun aLoadThatNeverCommitsIsRetried() {
        val h = host(); h.webView()
        assertEquals(1, h.loads)
        assertNull(h.intercept(Uri.parse(PageHost.PAGE_URL), true, false))   // e.g. a 204 on "/": no document starts
        idle(PageHost.COMMIT_TIMEOUT_MS)
        assertTrue(h.unloaded); assertFalse(h.proven)
        waitForLoad(h, 2)
    }

    // --- F3: once the link dies, nothing more goes out, even before main hears ---

    @Test fun aDeadLinkStopsSubresourcesAtOnce() {
        val h = provenPage()
        val sub = Uri.parse("http://127.0.0.1:8765/js/main.js")
        assertNull(h.intercept(sub, false, false))
        val t = Thread { onDead!!.invoke() }; t.start(); t.join()
        // main hasn't run the unload yet
        assertTrue(h.proven)
        assertEquals(403, h.intercept(sub, false, false)!!.statusCode)
        assertEquals(403, h.intercept(Uri.parse(PageHost.PAGE_URL), true, false)!!.statusCode)
        idle(0)
        assertTrue(h.unloaded)
        // a new proof resets it
        waitForLoad(h, 2)
        assertNull(h.intercept(sub, false, false))
    }

    @Test fun noSubresourceWithoutAProvenOrArmedLoad() {
        serve = Probe.DOWN
        val h = host(); h.webView()
        assertEquals(403, h.intercept(Uri.parse("http://127.0.0.1:8765/api/status"), false, false)!!.statusCode)
    }

    // --- N2: a redirect of the proven load is a failure, never followed ---

    @Test fun aRedirectIsNotFollowedAndRetriedWithBackoff() {
        val h = host(); h.webView()
        assertNull(h.intercept(Uri.parse(PageHost.PAGE_URL), true, false))
        assertEquals(403, h.intercept(Uri.parse("http://127.0.0.1:8765/elsewhere"), true, true)!!.statusCode)
        idle(0)
        assertTrue(h.unloaded); assertEquals(1, h.loads)
        idle(999); assertEquals("not at once: backoff", 1, h.loads)
        idle(1); assertEquals(2, h.loads)
    }

    // --- N1: the web view's storage is emptied once ---

    @Test fun storageIsClearedOnceOnly() {
        var n = 0
        ctx.getSharedPreferences("first_run", Context.MODE_PRIVATE).edit().clear().commit()
        assertTrue(FirstRun.clearOnce(ctx) { n++ })
        assertFalse(FirstRun.clearOnce(ctx) { n++ })
        assertEquals(1, n)
    }

    // --- F4: the app's own permission dialog keeps the page, real backgrounding drops it ---

    @Test fun ownPermissionDialogKeepsThePage() {
        Taylor.pageFactory = { host() }
        val ctl = Robolectric.buildActivity(MainActivity::class.java).setup()
        val act = ctl.get()
        act.showPage()
        val page = Taylor.page
        act.askPermission(android.Manifest.permission.RECORD_AUDIO, MainActivity.REQ_MIC)
        assertTrue(act.ownUiPending)
        ctl.pause().stop()
        assertSame(page, Taylor.page)
        act.onRequestPermissionsResult(MainActivity.REQ_MIC, arrayOf(android.Manifest.permission.RECORD_AUDIO), intArrayOf(-1))
        assertFalse(act.ownUiPending)
        assertSame("the answer reaches the same live page", page, Taylor.page)
        // real backgrounding with the service down still drops it: Fix4AddendumTest.stopWithoutAPickerDropsThePage...
    }

    // --- F5: one finish per (a, s), eviction, expiry; the code survives wrong tries; the app restarts once ---

    private fun memStore() = object : ServeLink.KeyStore { override var key: ByteArray? = null }
    private val words = "apple river stone cloud lamp tiger"
    private fun serve() = Request8Serve().apply { pairApp(words) }

    @Test fun pairingRestartsOnceOnAStaleStart() {
        val s = serve()
        var expireFirst = 1
        val http: (String, String, String?) -> String? = { m, path, b ->
            if (path == "/api/native/pair/finish" && expireFirst-- > 0) s.advance(61_000)
            s.http(m, path, b)
        }
        assertEquals(ServeLink.PairResult.OK, ServeLink(memStore(), http).pair(words))
        val s2 = serve()
        val always: (String, String, String?) -> String? = { m, path, b -> if (path.endsWith("finish")) """{"ok":false,"why":"unknown"}""" else s2.http(m, path, b) }
        assertEquals("only one automatic restart", ServeLink.PairResult.REFUSED, ServeLink(memStore(), always).pair(words))
    }

    private fun start(s: Request8Serve, a: String = LinkProof.nonce()) =
        a to JSONObject(s.http("POST", "/api/native/pair/start", JSONObject().put("a", a).toString())!!)

    private fun finish(s: Request8Serve, a: String, st: JSONObject, tag: String, t: String = st.getString("t"), exp: Long = st.getLong("exp")) =
        JSONObject(s.http("POST", "/api/native/pair/finish", JSONObject().put("a", a).put("s", st.getString("s"))
            .put("exp", exp).put("t", t).put("appTag", tag).toString())!!).optString("why", "ok")

    private fun right(a: String, st: JSONObject) = LinkProof.appTag(LinkProof.pairKey(words), a, st.getString("s"))

    /** R2: one finish per (a, s), in the order the request gives; a forged t or a past exp is refused. */
    @Test fun statelessStartRules() {
        val s = serve()
        val (a1, st1) = start(s)
        assertEquals("unknown", finish(s, a1, st1, right(a1, st1), t = "00".repeat(32)))
        assertEquals("unknown", finish(s, a1, st1, right(a1, st1), exp = st1.getLong("exp") + 600))   // t covers exp
        val (a2, st2) = start(s)
        s.advance(61_000)
        assertEquals("expired", finish(s, a2, st2, right(a2, st2)))
        val (a3, st3) = start(s)
        assertEquals("wrong", finish(s, a3, st3, "00".repeat(32)))
        assertEquals("used before the tag is looked at", "used", finish(s, a3, st3, right(a3, st3)))
        val (a4, st4) = start(s)
        assertEquals("ok", finish(s, a4, st4, right(a4, st4)))
        assertNotNull(s.key)
    }

    /** R2: another caller's starts can't stop the owner's start → finish. */
    @Test fun aThousandStartsFromAnotherCallerDontBlockTheOwner() {
        val s = serve()
        repeat(1_000) { start(s) }
        assertEquals(ServeLink.PairResult.OK, ServeLink(memStore(), s::http).pair(words))
    }

    @Test fun aWrongFinishCostsOnlyItsOwnStart() {
        val s = serve()
        repeat(100) { val (a, st) = start(s); assertEquals("wrong", finish(s, a, st, "00".repeat(32))) }
        assertEquals("the owner's code still pairs", ServeLink.PairResult.OK, ServeLink(memStore(), s::http).pair(words))
    }

    /** R1: serve.py keeps P, never the words; P is erased after success and after expiry. */
    @Test fun serveKeepsPNeverTheWordsAndErasesIt() {
        val s = Request8Serve()
        s.pairApp("Apple, river; stone  CLOUD-lamp tiger")
        val file = s.disk["app_pair_code.json"]!!
        assertEquals("7326fbfabab97fa50849e2fcd00136a367d35754f76cf7612101c1c91bdd3183", JSONObject(file).getString("p"))
        for (w in listOf("apple", "river", "stone", "cloud", "lamp", "tiger")) assertFalse(w, s.disk.values.any { it.lowercase().contains(w) })
        val ok = serve()
        assertEquals(ServeLink.PairResult.OK, ServeLink(memStore(), ok::http).pair(words))
        assertFalse("erased after success", ok.disk.containsKey("app_pair_code.json"))
        val late = serve()
        late.advance(31 * 60_000L)
        start(late)
        assertFalse("erased after expiry", late.disk.containsKey("app_pair_code.json"))
    }

    /** R2 app side: an answer that isn't a pairing answer is "busy", never "not his serve.py". */
    @Test fun busyIsNotNotProven() {
        val replies = listOf("", "Too Many Requests", "{}", """{"error":"server error"}""", """{"s":"${"a".repeat(64)}"}""",
            """{"serverTag":"${"a".repeat(64)}"}""", """{"s":"xyz","serverTag":"${"a".repeat(64)}"}""")
        for (r in replies) assertEquals(r, ServeLink.PairResult.BUSY, ServeLink(memStore()) { _, _, _ -> r }.pair(words))
        assertEquals(ServeLink.PairResult.NO_SERVER, ServeLink(memStore()) { _, _, _ -> null }.pair(words))
        val forged = JSONObject().put("s", "ab".repeat(32)).put("exp", 1).put("t", "cd").put("serverTag", "ef".repeat(32)).toString()
        assertEquals(ServeLink.PairResult.SERVER_NOT_PROVEN, ServeLink(memStore()) { _, _, _ -> forged }.pair(words))
        // FIX7 4: no live code is refused, not busy
        assertEquals(ServeLink.PairResult.REFUSED, ServeLink(memStore()) { _, _, _ -> """{"ok":false,"why":"no code"}""" }.pair(words))
        // a mismatch is never busy, even when the squatter leaves out exp and t
        val bare = JSONObject().put("s", "ab".repeat(32)).put("serverTag", "ef".repeat(32)).toString()
        assertEquals(ServeLink.PairResult.SERVER_NOT_PROVEN, ServeLink(memStore()) { _, _, _ -> bare }.pair(words))
        // a finish answer that isn't one: busy too
        val s = serve()
        assertEquals(ServeLink.PairResult.BUSY, ServeLink(memStore()) { m, path, b -> if (path.endsWith("finish")) "oops" else s.http(m, path, b) }.pair(words))
    }

    /** FIX6 nit: a redirect seen twice (shouldOverrideUrlLoading and intercept) doesn't double the backoff. */
    @Test fun aSecondSafetyUnloadDoesntDoubleTheBackoff() {
        val h = host(); h.webView()
        assertNull(h.intercept(Uri.parse(PageHost.PAGE_URL), true, false))
        probeTimes.clear()
        h.unloadForSafety("redirect"); h.unloadForSafety("redirect")
        val at = SystemClock.uptimeMillis()
        idle(1_000)
        assertEquals(1, probeTimes.size); assertEquals(at + 1_000, probeTimes[0])
    }
}
