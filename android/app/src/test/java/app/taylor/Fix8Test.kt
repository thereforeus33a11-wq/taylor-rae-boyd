package app.taylor

import app.taylor.page.LinkProof
import app.taylor.page.ServeLink
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import java.io.File

/** FIX8, on the request-8 models: all owner traffic gets reserved slots; bounded replay memory; the cookie. */
@RunWith(RobolectricTestRunner::class)
class Fix8Test {
    private val k = ByteArray(32) { it.toByte() }
    private val link = ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = k })

    /** 1: the paired Chrome page and the runner answer through 100 tricklers too. */
    @Test fun pairedPageAndRunnerUseReservedSlots() {
        val runner = LinkProof.nonce()
        val g = Request8Gate(k, runner)
        val owner = LinkProof.nonce(); g.pairedCookies += owner
        repeat(100) { g.accept("unauth", 0) }
        assertEquals(200, g.accept("paired", 500, owner))
        assertEquals(200, g.accept("runner", 500, runner))
        assertEquals("a wrong pairing cookie is unproven", 503, g.accept("paired", 500, LinkProof.nonce()))
        assertEquals("a wrong runner token is unproven", 503, g.accept("runner", 500, LinkProof.nonce()))
    }

    /** 2: the seen-c sets keep c 60 s, capped at 10 000, oldest out first. */
    @Test fun replayMemoryIsBounded() {
        val g = Request8Gate(k)
        val first = link.pageHeader()!!
        assertNotNull(g.pageLoad(first))
        repeat(Request8Serve.SEEN_CAP + 5) { g.pageLoad(link.pageHeader()) }
        assertEquals(Request8Serve.SEEN_CAP, g.pageSeenSize)
        assertNotNull("the oldest c fell out of the capped set", g.pageLoad(first))
        // each c is remembered until its own time + 60 s (FIX10 N-1); the loads above took real seconds
        g.clock = System.currentTimeMillis() + 61_000
        g.pageLoad(link.pageHeader(LinkProof.timedNonce(g.clock / 1000)))
        assertEquals("entries drop 60 s after their own time", 1, g.pageSeenSize)

        val s = Request8Serve().apply { pairApp("apple river stone cloud lamp tiger") }
        assertEquals(ServeLink.PairResult.OK, ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = null }, s::http).also { l ->
            assertEquals(ServeLink.PairResult.OK, l.pair("apple river stone cloud lamp tiger"))
            repeat(Request8Serve.SEEN_CAP + 5) { val q = l.aliveQuery()!!.split("&").associate { it.substringBefore("=") to it.substringAfter("=") }; s.alive(q["c"], q["m"]) }
        }.let { ServeLink.PairResult.OK })
        assertEquals(Request8Serve.SEEN_CAP, s.aliveSeenSize)
    }

    /** 3: the cookie is 32 random bytes, memory only; a stale one falls to the unproven pool quietly; a new proven
     *  load gets a fresh one. */
    @Test fun theCookieIsMemoryOnlyAndAStaleOneIsJustUnproven() {
        val g = Request8Gate(k)
        val cookie = g.pageLoad(link.pageHeader())!!
        assertEquals(64, cookie.length)
        repeat(48) { g.accept("unauth", 0) }
        assertEquals(200, g.accept("page", 0, cookie))
        g.restart()
        assertEquals("stale: the unproven pool, which is full", 503, g.accept("page", 0, cookie))
        val fresh = g.pageLoad(link.pageHeader())!!
        assertNotEquals(cookie, fresh)
        assertEquals(200, g.accept("page", 0, fresh))
    }

    /** 3: cookies and tokens are compared in constant time (LinkProof.same over every stored value). */
    @Test fun cookieCompareIsConstantTime() {
        val t = File("src/test/java/app/taylor/TestSupport.kt").readText()
        val body = t.substringAfter("private fun hasIn(").substringBefore("\n    }")
        assertTrue(body.contains("LinkProof.same("))
        for (bad in listOf("v in list", "list.contains(", "x == v", "v == x", "indexOf", "contentEquals")) assertFalse(bad, body.contains(bad))
        val accept = t.substringAfter("fun accept(kind: String").substringBefore("val live")
        assertFalse("no plain membership for cookies", accept.contains(" in cookies") || accept.contains(" in pairedCookies"))
    }
}
