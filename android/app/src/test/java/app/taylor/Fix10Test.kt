package app.taylor

import app.taylor.page.LinkProof
import app.taylor.page.ServeLink
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** FIX10, on the request-8 models. */
@RunWith(RobolectricTestRunner::class)
class Fix10Test {
    private val k = ByteArray(32) { it.toByte() }
    private val link = ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = k })

    // --- S-1: the front reader can't be beaten by fast streamers ---

    /** The verifier's repro as written: 255 fast streamers, the owner split (300 bytes), +50 KB each, one more at the cap. */
    @Test fun theVerifiersReproLeavesTheOwnerOpen() {
        var open = 0
        for (seed in 0 until 100) {
            val f = Request8Front(Request8Gate(k), java.util.Random(seed.toLong()))
            val attackers = (0 until 255).map { f.arrive(0, complete = false, bytes = 2_000).second!! }
            val owner = f.arrive(10, complete = false, bytes = 300).second!!
            attackers.forEach { f.more(it, 50_000) }                    // 50 ms later
            f.arrive(60, complete = false, bytes = 2_000)               // one more at the cap
            if (owner.open) open++
        }
        assertTrue("owner open in $open/100", open >= 99)
        println("FIX10 repro (as written): owner open in $open/100")
    }

    /** The same attack kept under the 8 KB cap, so only the eviction rule stands between the attackers and the owner. */
    @Test fun underTheHeaderCapTheOwnerStillStays() {
        var open = 0
        for (seed in 0 until 100) {
            val f = Request8Front(Request8Gate(k), java.util.Random(seed.toLong()))
            val attackers = (0 until 255).map { f.arrive(0, complete = false, bytes = 200).second!! }
            val owner = f.arrive(250, complete = false, bytes = 300).second!!
            attackers.forEach { f.more(it, 7_000) }                     // fast, but under 8 KB
            f.arrive(300, complete = false, bytes = 200)                // one more at the cap
            if (owner.open) open++
        }
        assertTrue("owner open in $open/100", open >= 99)
        println("FIX10 repro (under the cap): owner open in $open/100")
    }

    /** The owner's split request gets through a churning flood of 1 000 fast streamers. */
    @Test fun aSplitOwnerRequestGetsThroughAChurningFastFlood() {
        var ok = 0
        for (seed in 0 until 100) {
            val g = Request8Gate(k); val f = Request8Front(g, java.util.Random(seed.toLong()))
            var owner: Request8Front.P? = null
            var answer = 0
            for (i in 0 until 1_000) {
                val t = i.toLong()
                val a = f.arrive(t, complete = false, bytes = 1_000).second
                if (a != null) f.more(a, 50_000)
                if (i == 400) owner = f.arrive(t, complete = false, bytes = 300).second
                if (i == 450) answer = f.classified(owner!!, "alive", t)   // the rest, 50 ms later
            }
            if (answer == 200) ok++
        }
        assertTrue("$ok/100", ok >= 99)
    }

    @Test fun theHeaderSizeCap() {
        val f = Request8Front(Request8Gate(k))
        assertEquals(-1, f.arrive(0, complete = false, bytes = 8 * 1024 + 1).first)
        val (code, p) = f.arrive(0, complete = false, bytes = 8 * 1024 - 1)
        assertEquals(0, code); assertTrue(p!!.open)
        f.more(p, 2)
        assertFalse("crossing 8 KB later closes it too", p.open)
    }

    @Test fun atTheCapWithOnlyYoungWaitersTheArrivingOneGets503() {
        val f = Request8Front(Request8Gate(k))
        val waiters = (0 until f.cap).map { f.arrive(0, complete = false).second!! }
        val (code, p) = f.arrive(100, complete = false)
        assertEquals(503, code); assertFalse(p!!.open)
        assertTrue("nobody evicted", waiters.all { it.open })
        assertEquals(f.cap, f.pending.size)
    }

    // --- S-2: X-Taylor-Link and prove at most 5 s old ---

    @Test fun anOldPageHeaderGetsNoCookieAndTheAppsCookieStays() {
        val g = Request8Gate(k)
        val now = g.clock / 1000
        val appsCookie = g.pageLoad(link.pageHeader(LinkProof.timedNonce(now)))!!
        assertNull("6 s old", g.pageLoad(link.pageHeader(LinkProof.timedNonce(now - 6))))
        repeat(g.pool) { g.accept("unauth", 0) }
        assertEquals("the app's cookie still valid", 200, g.accept("page", 0, appsCookie))
        assertNotNull("4 s old works", g.pageLoad(link.pageHeader(LinkProof.timedNonce(now - 4))))
    }

    /** The app's probe can ride out SYN retransmits and still land inside prove's window, with margin. */
    @Test fun theProbesTimeoutsFitInsideProvesWindow() {
        assertTrue(ServeLink.CONNECT_MS >= 3_500)                       // past the ~3 s second retransmit
        val worst = ServeLink.CONNECT_MS + 2_000 + ServeLink.READ_MS   // + the front reader's 2 s header deadline
        assertTrue("$worst ms", worst <= Request8Time.PROVE_PAST * 1000 - 5_000)
    }

    /** prove has its own 15 s window (P2-SECRET amendment); X-Taylor-Link keeps 5 s. */
    @Test fun proveWindowIsFifteenSeconds() {
        val s = paired()
        val key = s.key!!
        val c10 = LinkProof.timedNonce(s.now() - 10)
        assertNotNull("10 s old prove is answered", s.prove(c10, LinkProof.mac(key, "app|prove|$c10")))
        val c16 = LinkProof.timedNonce(s.now() - 16)
        assertNull("16 s old prove is refused", s.prove(c16, LinkProof.mac(key, "app|prove|$c16")))
        val g = Request8Gate(key)
        assertNull("X-Taylor-Link still refused at 6 s", g.pageLoad(link.pageHeader(LinkProof.timedNonce(g.clock / 1000 - 6))))
    }

    // --- N-1: the future side and how long a c is remembered ---

    private fun paired() = Request8Serve().apply {
        pairApp("apple river stone cloud lamp tiger")
        ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = null }, ::http).pair("apple river stone cloud lamp tiger")
    }

    @Test fun theFutureSideIsFiveSeconds() {
        val s = paired(); val key = s.key!!
        val c5 = LinkProof.timedNonce(s.now() + 5); val c6 = LinkProof.timedNonce(s.now() + 6)
        assertEquals(200, s.alive(c5, LinkProof.mac(key, "app|alive|$c5")))
        assertEquals(403, s.alive(c6, LinkProof.mac(key, "app|alive|$c6")))
        assertNull(s.prove(c6, LinkProof.mac(key, "app|prove|$c6")))
        val g = Request8Gate(key)
        assertNull(g.pageLoad(link.pageHeader(LinkProof.timedNonce(g.clock / 1000 + 6))))
    }

    @Test fun aFutureDatedCIsStillAReplayAtPlusSixtyFour() {
        val s = paired(); val key = s.key!!
        val start = s.now()
        val c = LinkProof.timedNonce(start + 5); val m = LinkProof.mac(key, "app|alive|$c")
        assertEquals(200, s.alive(c, m))
        s.advanceTo((start + 64) * 1000)
        assertEquals("still remembered: its own time + 60 s hasn't passed", 403, s.alive(c, m))
    }

    @Test fun theSeenSetNeverGrowsPastTheWindow() {
        val s = paired(); val key = s.key!!
        val start = s.now()
        for (i in 0 until 300) {
            s.advanceTo((start + i) * 1000)
            val c = LinkProof.timedNonce(s.now()); s.alive(c, LinkProof.mac(key, "app|alive|$c"))
        }
        assertTrue("${s.aliveSeenSize}", s.aliveSeenSize <= 62)
    }
}
