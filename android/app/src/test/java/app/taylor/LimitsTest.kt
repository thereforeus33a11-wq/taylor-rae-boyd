package app.taylor

import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/**
 * Request 8's documented limits (P2-SECRET S1). They are accepted, like CPU. These tests pin them, so a future change
 * can't silently make them worse.
 */
@RunWith(RobolectricTestRunner::class)
class LimitsTest {
    private val k = ByteArray(32) { it.toByte() }

    /** Case C: the owner's second segment arrives 300 ms late under one stalled arrival a millisecond. */
    fun caseC(): Int {
        var open = 0
        for (seed in 0 until 100) {
            val f = Request8Front(Request8Gate(k), java.util.Random(seed.toLong()))
            var owner: Request8Front.P? = null
            for (t in 0L until 2_000L) {
                if (t == 1_000L) owner = f.arrive(t, complete = false, bytes = 300).second
                f.arrive(t, complete = false)
                if (t == 1_300L) { if (owner != null && owner.open) open++; break }
            }
        }
        return open
    }

    @Test fun caseCSplitRequest300msLateUnderAFlood() {
        val open = caseC()
        println("LIMIT case C: owner open in $open/100")
        assertTrue("case C got worse: $open/100", open >= MEASURED_C)
    }

    /** Case E: a young flood (every waiter under 200 ms) refuses the owner's split request with 503. */
    @Test fun caseEYoungFloodRefusesTheSplitOwner() {
        val f = Request8Front(Request8Gate(k))
        for (t in 0L until 256L) f.arrive(t / 3, complete = false)            // 256 waiters, all under 200 ms
        val (code, p) = f.arrive(100, complete = false, bytes = 300)
        assertEquals("a refusal the owner sees (503), not a silent drop", 503, code)
        assertFalse(p!!.open)
        // and a request that arrives whole is never refused by it: classified on the first read
        assertEquals(200, f.arrive(100, complete = true, kind = "alive").first)
    }

    /** Measured on this model with seeds 0-99 (the verifier measured 16/100 on its harness). */
    companion object { const val MEASURED_C = 15 }
}
