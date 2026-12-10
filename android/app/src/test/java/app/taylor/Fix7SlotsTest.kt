package app.taylor

import android.content.Context
import android.webkit.WebView
import androidx.test.core.app.ApplicationProvider
import app.taylor.gate.GateInputs
import app.taylor.page.LinkProof
import app.taylor.page.PageHost
import app.taylor.page.Probe
import app.taylor.page.ServeLink
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf

/** FIX7 3' (amended): slow clients can't starve the owner; on the request-8 model and the app's proven load. */
@RunWith(RobolectricTestRunner::class)
class Fix7SlotsTest {
    private val ctx: Context = ApplicationProvider.getApplicationContext()
    private val k = ByteArray(32) { it.toByte() }
    private val link = ServeLink(object : ServeLink.KeyStore { override var key: ByteArray? = k })

    @Test fun aHundredTricklersDontStarveTheOwner() {
        val g = Request8Gate(k)
        val codes = (1..100).map { g.accept("unauth", 0) }
        assertEquals(48, codes.count { it == 200 }); assertEquals(52, codes.count { it == 503 })
        val cookie = g.pageLoad(link.pageHeader())
        assertNotNull(cookie)
        assertEquals(200, g.accept("prove-auth", 500))
        assertEquals(200, g.accept("alive", 500))
        assertEquals(200, g.accept("page", 500, cookie))
        assertEquals("unproven traffic never takes a reserved slot", 503, g.accept("page", 500, null))
        assertEquals(503, g.accept("page", 500, "made-up-cookie"))
    }

    @Test fun aTricklingClientIsCutAtTheTotalDeadline() {
        val g = Request8Gate(k)
        g.accept("unauth", 0)
        val c = g.conns.single()
        for (t in 1_000L..9_000L step 1_000) { g.trickle(c, t); g.sweep(t) }
        assertTrue("still within 10 s", c.open)
        g.trickle(c, 10_000); g.sweep(10_000)
        assertFalse("cut at 10 s however slowly it trickles", c.open)
        // and the idle timeout still cuts a silent one
        g.accept("unauth", 20_000)
        val quiet = g.conns.last(); g.sweep(25_000)
        assertFalse(quiet.open)
    }

    @Test fun thePageTokenNeedsKAndIsNotReplayable() {
        val g = Request8Gate(k)
        val h = link.pageHeader()!!
        assertNotNull(g.pageLoad(h))
        assertNull("replayed c", g.pageLoad(h))
        val c = LinkProof.nonce()
        assertNull("wrong m", g.pageLoad("c=$c&m=${"00".repeat(32)}"))
        assertNull("no header", g.pageLoad(null))
        assertNull("unpaired serve.py", Request8Gate(null).pageLoad(link.pageHeader()))
    }

    /** The app's proven load carries X-Taylor-Link, valid for K. */
    @Test fun theProvenLoadCarriesThePageHeader() {
        Taylor.stopped = false; Taylor.gate.update(GateInputs.SAFE)
        val h = PageHost(ctx, make = { WebView(it) }, probe = { it(Probe.PROVEN) }, keepAlive = NO_KEEPALIVE,
            linkHeader = { link.pageHeader() })
        h.webView()
        val sent = shadowOf(h.webView()).lastAdditionalHttpHeaders
        val value = sent?.get(PageHost.LINK_HEADER)
        assertNotNull(value)
        assertNotNull(Request8Gate(k).pageLoad(value))
    }
}
