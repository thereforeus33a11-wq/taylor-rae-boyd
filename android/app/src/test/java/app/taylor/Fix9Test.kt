package app.taylor

import app.taylor.page.LinkProof
import app.taylor.page.ServeLink
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** FIX9, on the request-8 models and ServeLink. */
@RunWith(RobolectricTestRunner::class)
class Fix9Test {
    private val k = ByteArray(32) { it.toByte() }
    private val link = ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = k })
    private fun q(s: String) = s.split("&").associate { it.substringBefore("=") to it.substringAfter("=") }

    // --- M1: the 10 s deadline covers only the request arriving ---

    @Test fun anAliveLinkIsStillOpenAtSixtySeconds() {
        val g = Request8Gate(k)
        assertEquals(200, g.accept("alive", 0)); val c = g.conns.last()
        g.complete(c, 100)
        var t = 100L
        while (t <= 60_000) { g.write(c, t); g.sweep(t); t += 500 }
        assertTrue(c.open)
    }

    @Test fun anSseStreamIsStillOpenAtSixtySeconds() {
        val g = Request8Gate(k)
        val cookie = g.pageLoad(link.pageHeader())!!
        assertEquals(200, g.accept("sse", 0, cookie)); val c = g.conns.last()
        g.complete(c, 50)
        var t = 50L
        while (t <= 60_000) { if (t % 2_000 == 50L) g.write(c, t); g.sweep(t); t += 250 }
        assertTrue(c.open)
    }

    @Test fun aLongHandlerIsNotCut() {
        val g = Request8Gate(k)
        val cookie = g.pageLoad(link.pageHeader())!!
        g.accept("page", 0, cookie); val c = g.conns.last()
        g.complete(c, 200)                       // request in; the handler (a brain call) works 30 s, writing nothing
        for (t in 1_000L..30_000L step 1_000) g.sweep(t)
        assertTrue(c.open)
    }

    @Test fun headersTrickledInAreCutAtTenSeconds() {
        val g = Request8Gate(k)
        g.accept("unauth", 0); val c = g.conns.last()
        for (t in 1_000L..9_000L step 1_000) { g.trickle(c, t); g.sweep(t) }
        assertTrue(c.open)
        g.trickle(c, 10_000); g.sweep(10_000)
        assertFalse(c.open)
    }

    // --- S1: prove is authenticated; a bare prove is unproven traffic ---

    @Test fun bareProvesNeverTakeTheOwnersSlots() {
        val g = Request8Gate(k)
        repeat(g.reserved) { assertEquals(200, g.accept("prove", 0)) }   // bare: the unproven pool
        assertEquals(200, g.accept("alive", 100))
        assertEquals(200, g.accept("page", 100, g.pageLoad(link.pageHeader())))
        assertEquals(200, g.accept("prove-auth", 100))
    }

    @Test fun proveIsNoFreeOracle() {
        val s = Request8Serve().apply { pairApp("apple river stone cloud lamp tiger") }
        assertEquals(ServeLink.PairResult.OK, ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = null }, s::http)
            .let { val l = it; l.pair("apple river stone cloud lamp tiger") })
        val c = LinkProof.timedNonce()
        assertNull("bare", s.prove(c, null))
        assertNull("wrong m", s.prove(c, "00".repeat(32)))
        assertNotNull(s.prove(c, LinkProof.mac(s.key!!, "app|prove|$c")))
        assertNull("replay", s.prove(c, LinkProof.mac(s.key!!, "app|prove|$c")))
    }

    // --- S2 (rule B): classify on the first read; at the cap the slowest sender goes ---

    @Test fun headerPhaseTricklersDontBlockTheOwner() {
        val g = Request8Gate(k); val f = Request8Front(g)
        repeat(48) { f.arrive(0, complete = false) }                 // stuck in the header phase
        assertEquals(200, f.arrive(500, complete = true, kind = "alive").first)
        assertEquals("no pool slot taken by unclassified sockets", 1, g.conns.size)
    }

    /** 1 000 connect-and-stall tricklers churning; the owner's prove, alive and page answer in at least 99 of 100 runs. */
    @Test fun theOwnerGetsThroughAChurningFlood() {
        var ok = 0
        for (run in 0 until 100) {
            val g = Request8Gate(k); val f = Request8Front(g, java.util.Random(run.toLong()))
            val cookie = g.pageLoad(link.pageHeader())
            var t = 0L
            repeat(1_000) { f.arrive(t, complete = false, bytes = if (it % 3 == 0) 1 else 0); t += 2 }
            // the owner arrives mid-flood; its request comes in one segment, so it's classified on the first read
            val a = f.arrive(t, true, kind = "prove-auth").first
            val b = f.arrive(t + 1, true, kind = "alive").first
            val c = f.arrive(t + 2, true, kind = "page", cookie = cookie).first
            repeat(1_000) { f.arrive(t + 3 + it, complete = false) }
            if (a == 200 && b == 200 && c == 200) ok++
        }
        assertTrue("$ok of 100", ok >= 99)
    }

    /** A request split over two segments: at the cap an old waiter goes (FIX10 S-1), the arriving owner stays. */
    @Test fun atTheCapAnOldWaiterGoesNotTheOwner() {
        val g = Request8Gate(k); val f = Request8Front(g, java.util.Random(7))
        repeat(f.cap) { f.arrive(0, complete = false) }               // stalled: no bytes
        val (code, owner) = f.arrive(300, complete = false, bytes = 300)
        assertEquals("kept, waiting for its second segment", 0, code)
        assertTrue(owner!!.open)
        assertEquals(f.cap, f.pending.size)
        assertEquals(200, f.classified(owner, "alive", 150))
        f.sweep(2_010)
        assertTrue("the 2 s header deadline closes the stalled ones", f.pending.isEmpty())
    }

    /** A: a new proven load replaces the cookie; the old one falls to the pool. */
    @Test fun aNewProvenLoadReplacesTheCookie() {
        val g = Request8Gate(k)
        val first = g.pageLoad(link.pageHeader())!!
        val second = g.pageLoad(link.pageHeader())!!
        repeat(g.pool) { g.accept("unauth", 0) }
        assertEquals(200, g.accept("page", 0, second))
        assertEquals("the old cookie is unproven traffic now", 503, g.accept("page", 0, first))
    }

    // --- S3: timed challenges; nothing of them in the logs ---

    @Test fun aCapturedChallengeOverSixtySecondsOldIsRefused() {
        val s = Request8Serve().apply { pairApp("apple river stone cloud lamp tiger") }
        ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = null }, s::http).pair("apple river stone cloud lamp tiger")
        val key = s.key!!
        // dated from each model's own clock, so a second ticking over during the test can't make it 60
        val old = LinkProof.timedNonce(s.now() - 61)
        assertEquals(403, s.alive(old, LinkProof.mac(key, "app|alive|$old")))
        assertNull(s.prove(old, LinkProof.mac(key, "app|prove|$old")))
        val g = Request8Gate(key)
        val oldPage = LinkProof.timedNonce(g.clock / 1000 - 61)
        assertNull(g.pageLoad("c=$oldPage&m=${LinkProof.mac(key, "app|page|$oldPage")}"))
        val fresh = LinkProof.timedNonce()
        assertEquals(200, s.alive(fresh, LinkProof.mac(key, "app|alive|$fresh")))
        // the app's own challenges are timed
        assertNotNull(LinkProof.timeOf(q(ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = key }).aliveQuery()!!)["c"]))
        assertNotNull(LinkProof.timeOf(q(link.pageHeader()!!)["c"]))
    }

    @Test fun theLogHoldsNoChallengeOrMac() {
        val s = Request8Serve().apply { pairApp("apple river stone cloud lamp tiger") }
        ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = null }, s::http).pair("apple river stone cloud lamp tiger")
        val c = LinkProof.timedNonce(); val m = LinkProof.mac(s.key!!, "app|alive|$c")
        s.alive(c, m); s.prove(c, m)
        assertTrue(s.log.isNotEmpty())
        for (line in s.log) { assertFalse(line, line.contains(c) || line.contains(m) || line.contains("?")) }
    }

    /** The app's probe is authenticated once paired (and bare before). */
    @Test fun theAppsProbeIsAuthenticated() {
        var asked = ""
        ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = k }) { _, path, _ -> asked = path; "{}" }.probe()
        val p = q(asked.substringAfter('?'))
        assertNotNull(LinkProof.timeOf(p["c"])); assertEquals(LinkProof.mac(k, "app|prove|${p["c"]}"), p["m"])
        ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = null }) { _, path, _ -> asked = path; "{}" }.probe()
        assertFalse(asked.contains("m="))
    }
}
