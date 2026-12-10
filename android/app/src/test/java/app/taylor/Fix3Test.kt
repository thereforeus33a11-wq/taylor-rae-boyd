package app.taylor

import android.content.ComponentName
import android.content.Context
import android.net.Uri
import android.os.Looper
import android.webkit.PermissionRequest
import android.webkit.ValueCallback
import android.webkit.WebView
import androidx.test.core.app.ApplicationProvider
import app.taylor.gate.GateInputs
import app.taylor.hands.ImeSwap
import app.taylor.host.HostChannel
import app.taylor.page.LinkProof
import app.taylor.page.LinkProof.hexToBytes
import app.taylor.page.LinkProof.toHex
import app.taylor.page.MediaGate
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
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import java.time.Duration

/** The lead's third review round (FIX3). */
@RunWith(RobolectricTestRunner::class)
class Fix3Test {
    private val ctx: Context = ApplicationProvider.getApplicationContext()
    private fun idle(ms: Long) = shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms))

    @Before fun clean() {
        Taylor.stopped = false; Taylor.mediaOkThisProcess = false
        Taylor.host = HostChannel.Unpaired; Taylor.gate.update(GateInputs.SAFE); Taylor.facts.clear(); Taylor.dropPage()
    }
    @After fun after() = clean()

    // --- the proof (N1) ---

    /** The same numbers as the Python reference in app__serve.py.md 8, so both halves agree byte for byte. */
    @Test fun matchesTheServeSideReference() {
        val code = "Apple, river; stone  CLOUD-lamp tiger"
        val a = "00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff"
        val s = "ffeeddccbbaa99887766554433221100ffeeddccbbaa99887766554433221100"
        val c = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
        assertEquals("apple river stone cloud lamp tiger", LinkProof.norm(code))
        val p = LinkProof.pairKey(code)
        assertEquals("7326fbfabab97fa50849e2fcd00136a367d35754f76cf7612101c1c91bdd3183", p.toHex())
        assertEquals("c0c327d1d441b9c36cd3348db2ba33d92ed67b8c97ce6cb463c9c1eacdc5a40e", LinkProof.serverTag(p, a, s))
        assertEquals("d8b124fe6adfdc584bc38e0afeb22f17b1ebed8036ee6c16cd35b2b45aff5c06", LinkProof.appTag(p, a, s))
        val k = LinkProof.linkKey(p, a, s)
        assertEquals("ab7ad0c3b68d6521ebc96586cc5046d85bde2fce9468cb26d8ee5cda584c1e8b", k.toHex())
        assertEquals("d05d1e42c119bff4d124b015d1c4bb812c90882d1cb6fd2ecfadd2b032f90aae", LinkProof.proof(k, c))
    }

    /** A stand-in for serve.py's half (app__serve.py.md 8), in Kotlin, for the round trip. */
    private class FakeServe(val words: String) {
        var key: ByteArray? = null
        private var pending: Pair<String, String>? = null
        val seen = mutableListOf<String>()
        fun http(method: String, path: String, body: String?): String? {
            seen += "$method ${path.substringBefore('?')}"
            val p = LinkProof.pairKey(words)
            return when {
                path == "/api/native/pair/start" -> {
                    val a = JSONObject(body!!).getString("a"); val s = LinkProof.nonce(); pending = a to s
                    JSONObject().put("s", s).put("serverTag", LinkProof.serverTag(p, a, s)).toString()
                }
                path == "/api/native/pair/finish" -> {
                    val j = JSONObject(body!!); val (a, s) = pending ?: return "{\"ok\":false}"
                    val ok = j.getString("a") == a && j.getString("s") == s && LinkProof.same(j.getString("appTag"), LinkProof.appTag(p, a, s))
                    if (ok) key = LinkProof.linkKey(p, a, s)
                    pending = null
                    JSONObject().put("ok", ok).toString()
                }
                path.startsWith("/api/native/prove?c=") -> {
                    val k = key ?: return "{}"
                    JSONObject().put("proof", LinkProof.proof(k, path.substringAfter("c="))).toString()
                }
                else -> ""
            }
        }
    }

    private fun memStore() = object : ServeLink.KeyStore { override var key: ByteArray? = null }

    @Test fun pairsThenProves() {
        val words = "apple river stone cloud lamp tiger"
        val serve = FakeServe(words)
        val store = memStore()
        val link = ServeLink(store, serve::http)
        assertEquals(Probe.UNPROVEN, link.probe())                       // something answers, but no key yet
        assertEquals(ServeLink.PairResult.OK, link.pair(words))
        assertArrayEquals(serve.key, store.key)
        assertEquals(Probe.PROVEN, link.probe())
        assertEquals(Probe.PROVEN, link.probe())                         // a fresh challenge each time
    }

    /** N1: a squatter answering 200 to everything is never his serve.py. */
    @Test fun aSquatterThatAnswers200IsNeverProven() {
        val store = memStore().apply { key = ByteArray(32) { it.toByte() } }
        val replies = listOf("", "{}", "{\"proof\":\"\"}", "{\"proof\":\"${"0".repeat(64)}\"}", "<html>ok</html>")
        for (r in replies) assertEquals(r, Probe.UNPROVEN, ServeLink(store, { _, _, _ -> r }).probe())
        // replaying an earlier proof doesn't work: the challenge is fresh each time
        var last: String? = null
        val replay = ServeLink(store) { _, path, _ ->
            val c = path.substringAfter("c=")
            val out = last ?: LinkProof.proof(store.key!!, "not-$c"); last = JSONObject().put("proof", LinkProof.proof(store.key!!, c)).toString()
            if (out.startsWith("{")) out else JSONObject().put("proof", out).toString()
        }
        replay.probe(); assertEquals(Probe.UNPROVEN, replay.probe())
        assertEquals(Probe.DOWN, ServeLink(store, { _, _, _ -> null }).probe())
    }

    /** N1: pairing with a squatter (or the wrong words) never sends the app's tag and keeps no key. */
    @Test fun pairingWithASquatterSendsNothing() {
        val squat = mutableListOf<String>()
        val store = memStore()
        val r = ServeLink(store) { m, path, _ ->
            squat += "$m $path"
            JSONObject().put("s", "ab".repeat(32)).put("serverTag", "cd".repeat(32)).toString()
        }.pair("apple river stone cloud lamp tiger")
        assertEquals(ServeLink.PairResult.SERVER_NOT_PROVEN, r)
        assertEquals(listOf("POST /api/native/pair/start"), squat)
        assertNull(store.key)
        val serve = FakeServe("apple river stone cloud lamp tiger")
        assertEquals(ServeLink.PairResult.SERVER_NOT_PROVEN, ServeLink(store, serve::http).pair("apple river stone cloud lamp tigers"))
        assertFalse(serve.seen.contains("POST /api/native/pair/finish"))
        assertEquals(ServeLink.PairResult.BAD_WORDS, ServeLink(store, serve::http).pair("apple river"))
        assertNull(store.key)
    }

    @Test fun noMediaForAnUnprovenPageEvenWithTheOwnersOk() {
        val both = MediaGate.Ask(true, true); val none = MediaGate.Ask(false, false)
        val g = GateInputs(ears = true, eyes = true)
        assertEquals(none, MediaGate.allowed(both, true, false, false, false, g, true))
        assertEquals(none, MediaGate.allowed(both, true, false, false, true, g, true))
        assertEquals(both, MediaGate.allowed(both, true, false, true, false, g, true))
    }

    private fun permission(h: PageHost): MutableList<String> {
        val out = mutableListOf<String>()
        shadowOf(h.webView()).webChromeClient!!.onPermissionRequest(object : PermissionRequest() {
            override fun getOrigin() = Uri.parse("http://127.0.0.1:8765/")
            override fun getResources() = arrayOf(RESOURCE_AUDIO_CAPTURE)
            override fun grant(resources: Array<out String>) { out += "grant" }
            override fun deny() { out += "deny" }
        })
        return out
    }

    /** N1 + FIX4 M2 end to end with a fake squatter: nothing loads, ever; media and facts never reach it. */
    @Test fun aSquatterGetsNoPageNoMediaNoFactsNoBridge() {
        Taylor.mediaOkThisProcess = true
        // a web view whose page answers 'ok' to everything, as a squatter's would
        val h = PageHost(ctx, make = { c -> object : WebView(c) {
            override fun evaluateJavascript(script: String, resultCallback: ValueCallback<String>?) { resultCallback?.onReceiveValue(PageBridge.OK) }
        } }, probe = { it(Probe.UNPROVEN) }, keepAlive = NO_KEEPALIVE)
        h.webView(); idle(60_000)
        assertEquals("no load while unproven, no unproven view", 0, h.loads)
        assertEquals(Probe.UNPROVEN, h.lastProbe)
        assertFalse(h.proven); assertFalse(h.bridged)
        assertEquals(listOf("deny"), permission(h))
        Taylor.fact("[The long press on their phone calls you up now.]")
        h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)   // even if a squatter's page got in
        h.flushFacts()
        assertFalse(h.proven)
        assertEquals("facts stay queued", 1, Taylor.facts.size())
        assertEquals(listOf("deny"), permission(h))
        // the same, proven: media under the owner's OK, and the queued fact delivered
        val q = PageHost(ctx, make = { c -> object : WebView(c) {
            override fun evaluateJavascript(script: String, resultCallback: ValueCallback<String>?) { resultCallback?.onReceiveValue(PageBridge.OK) }
        } }, probe = { it(Probe.PROVEN) }, keepAlive = NO_KEEPALIVE)
        q.webView(); q.pageStarted(PageHost.PAGE_URL); q.pageFinished(PageHost.PAGE_URL)
        assertTrue(q.proven)
        assertEquals(0, Taylor.facts.size())
        assertEquals(listOf("grant"), permission(q))
    }

    // --- N2: pause is its own hook ---

    @Test fun pauseIsToldApartFromStop() {
        val scripts = mutableListOf<String>()
        val h = PageHost(ctx, make = { c -> object : WebView(c) {
            override fun evaluateJavascript(script: String, resultCallback: ValueCallback<String>?) { scripts += script; super.evaluateJavascript(script, resultCallback) }
        } }, probe = { it(Probe.PROVEN) }, keepAlive = NO_KEEPALIVE)
        h.webView(); h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
        h.stopMedia(Taylor.SOURCE_PAUSE)
        assertTrue(scripts.any { it.contains("n.paused(") }); assertFalse(scripts.any { it.contains("n.stopped(") })
        assertEquals(PageBridge.MEDIA_ENDED, scripts.last())
        scripts.clear()
        h.stopMedia("tile")
        assertTrue(scripts.any { it.contains("n.stopped(") }); assertFalse(scripts.any { it.contains("n.paused(") })
    }

    // --- N3: keyboard ids in either spelling ---

    @Test fun keyboardIdsMatchInEitherSpelling() {
        for (id in listOf("app.taylor/.keyboard.TaylorKeyboard", "app.taylor/app.taylor.keyboard.TaylorKeyboard",
            "com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME", "x.y/.Z")) {
            assertEquals(id, ComponentName.unflattenFromString(id)!!.flattenToString(), ImeSwap.canon(id))
        }
        assertTrue(ImeSwap.same("app.taylor/.keyboard.TaylorKeyboard", "app.taylor/app.taylor.keyboard.TaylorKeyboard"))
        // the owner saved in short form, Android reports the long form: switch back is "already there", no switch
        val store = object : ImeSwap.Store { override var ownerIme: String? = "owner.pkg/.Ime" }
        var cur: String? = "owner.pkg/owner.pkg.Ime"; var switches = 0
        val s = ImeSwap(store, { cur }, { cur = it; switches++; true }, "app.taylor/.keyboard.TaylorKeyboard")
        assertTrue(s.switchBack().switched); assertEquals(0, switches); assertNull(store.ownerIme)
        // his keyboard reported in the long form is still his: switchIn doesn't save it as the owner's
        cur = "app.taylor/app.taylor.keyboard.TaylorKeyboard"
        assertFalse(s.switchIn().switched); assertNull(store.ownerIme)
    }
}
