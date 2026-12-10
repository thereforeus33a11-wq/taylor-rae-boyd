package app.taylor

import app.taylor.page.LinkProof
import app.taylor.page.ServeLink
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** The lead's seventh review round (FIX7), against the request-8 model and the app's ServeLink. */
@RunWith(RobolectricTestRunner::class)
class Fix7Test {
    private val words = "apple river stone cloud lamp tiger"
    private fun memStore() = object : ServeLink.KeyStore { override var key: ByteArray? = null }
    private fun paired(): Pair<Request8Serve, ServeLink> {
        val s = Request8Serve().apply { pairApp(words) }
        val link = ServeLink(memStore(), s::http)
        assertEquals(ServeLink.PairResult.OK, link.pair(words))
        return s to link
    }
    private fun query(q: String): Pair<String?, String?> {
        val m = q.split("&").associate { it.substringBefore("=") to it.substringAfter("=") }
        return m["c"] to m["m"]
    }

    /** 1: a stale code is unlinked at boot. */
    @Test fun aStaleCodeIsUnlinkedAtBoot() {
        val s = Request8Serve().apply { pairApp(words) }
        s.advance(31 * 60_000L)
        s.boot()
        assertFalse(s.disk.containsKey("app_pair_code.json"))
        val fresh = Request8Serve().apply { pairApp(words) }
        fresh.boot()
        assertTrue("a live code stays", fresh.disk.containsKey("app_pair_code.json"))
    }

    /** 1: with no calls at all, the code is gone once until passes. */
    @Test fun theCodeGoesAtUntilWithNoCalls() {
        val s = Request8Serve().apply { pairApp(words) }
        s.advance(30 * 60_000L + 1_000); s.tick()
        assertFalse(s.disk.containsKey("app_pair_code.json"))
    }

    /** 2: the app's alive query is authenticated with K and fresh each time. */
    @Test fun theAppsAliveQueryIsAuthenticated() {
        val (s, link) = paired()
        val (c, m) = query(link.aliveQuery()!!)
        assertNotNull("a timed c", LinkProof.timeOf(c)); assertEquals(LinkProof.mac(s.key!!, "app|alive|$c"), m)
        assertEquals(200, s.alive(c, m))
        assertNotEquals(c, query(link.aliveQuery()!!).first)
        assertNull("not paired: no link at all", ServeLink(memStore()).aliveQuery())
    }

    /** 2: an unauthenticated flood gets 403 at once and never holds a link; the owner's link survives it. */
    @Test fun anUnauthenticatedFloodHoldsNothing() {
        val (s, link) = paired()
        val (oc, om) = query(link.aliveQuery()!!)
        assertEquals(200, s.alive(oc, om))
        repeat(1_000) {
            val c = LinkProof.timedNonce()   // timely, so only m stands between it and a link
            assertEquals(403, s.alive(c, null))
            assertEquals(403, s.alive(c, "00".repeat(32)))
            assertEquals(403, s.alive("nothex", "00".repeat(32)))
        }
        assertEquals(listOf(oc), s.aliveOpen.toList())
    }

    /** 2: a replayed c is refused; a 5th authenticated link evicts the oldest. */
    @Test fun replayRefusedAndTheCapEvictsTheOldest() {
        val (s, link) = paired()
        val first = query(link.aliveQuery()!!)
        assertEquals(200, s.alive(first.first, first.second))
        assertEquals("replay", 403, s.alive(first.first, first.second))
        repeat(4) { val (c, m) = query(link.aliveQuery()!!); assertEquals(200, s.alive(c, m)) }
        assertEquals(4, s.aliveOpen.size)
        assertEquals(listOf(first.first), s.aliveClosed)
    }

    /** 4: no live code is refused (never made, or past until), not busy. */
    @Test fun noCodeIsRefused() {
        val never = Request8Serve()
        assertEquals(ServeLink.PairResult.REFUSED, ServeLink(memStore(), never::http).pair(words))
        val late = Request8Serve().apply { pairApp(words); advance(31 * 60_000L) }
        assertEquals(ServeLink.PairResult.REFUSED, ServeLink(memStore(), late::http).pair(words))
    }

    /** 5e: malformed finish bodies get "unknown", no exception. */
    @Test fun malformedFinishBodiesAreUnknown() {
        val s = Request8Serve().apply { pairApp(words) }
        val good = JSONObject().put("a", "ab".repeat(32)).put("s", "cd".repeat(32)).put("exp", s.now() + 60)
            .put("t", "ef".repeat(32)).put("appTag", "01".repeat(32))
        val bodies = listOf("", "not json", "{}", "[]",
            JSONObject(good.toString()).put("a", "xyz").toString(),
            JSONObject(good.toString()).remove("s").let { good.toString().replace("\"s\":\"${"cd".repeat(32)}\",", "") },
            JSONObject(good.toString()).put("t", 7).toString(),
            JSONObject(good.toString()).put("exp", "soon").toString(),
            JSONObject(good.toString()).put("exp", 1.5).toString(),
            JSONObject(good.toString()).put("appTag", JSONObject.NULL).toString())
        for (b in bodies) assertEquals(b, "unknown", JSONObject(s.http("POST", "/api/native/pair/finish", b)!!).getString("why"))
    }

    /** 5a: the used set holds at most 10 000, oldest out first, and drops entries at exp. */
    @Test fun theUsedSetIsCappedAndExpires() {
        val s = Request8Serve().apply { pairApp(words) }
        val first = mutableListOf<String>()
        repeat(10_050) {
            val a = LinkProof.nonce()
            val st = JSONObject(s.http("POST", "/api/native/pair/start", JSONObject().put("a", a).toString())!!)
            if (it < 50) first += "$a|${st.getString("s")}"
            s.http("POST", "/api/native/pair/finish", JSONObject().put("a", a).put("s", st.getString("s"))
                .put("exp", st.getLong("exp")).put("t", st.getString("t")).put("appTag", "00".repeat(32)).toString())
        }
        assertEquals(10_000, s.used.size)
        assertTrue("oldest out first", first.none { it in s.used })
        s.advance(61_000)
        val a = LinkProof.nonce()
        val st = JSONObject(s.http("POST", "/api/native/pair/start", JSONObject().put("a", a).toString())!!)
        s.http("POST", "/api/native/pair/finish", JSONObject().put("a", a).put("s", st.getString("s"))
            .put("exp", st.getLong("exp")).put("t", st.getString("t")).put("appTag", "00".repeat(32)).toString())
        assertEquals("expired entries dropped", 1, s.used.size)
    }
}
