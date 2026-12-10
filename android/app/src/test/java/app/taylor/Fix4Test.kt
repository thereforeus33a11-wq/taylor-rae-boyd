package app.taylor

import android.content.Context
import android.net.Uri
import android.os.Looper
import android.webkit.PermissionRequest
import android.webkit.ValueCallback
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import androidx.test.core.app.ApplicationProvider
import app.taylor.gate.GateInputs
import app.taylor.host.HostChannel
import app.taylor.page.PageBridge
import app.taylor.page.PageHost
import app.taylor.page.Probe
import app.taylor.page.SwBlock
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import java.io.File
import java.time.Duration

/** The lead's fourth review round (FIX4): the page is held to the proof after the load. */
@RunWith(RobolectricTestRunner::class)
class Fix4Test {
    private val ctx: Context = ApplicationProvider.getApplicationContext()
    private fun idle(ms: Long) = shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms))

    /** What the fake serve.py answers now; flip it to play a dead serve.py and a squatter. */
    private var serve = Probe.PROVEN
    private var probes = 0
    private val scripts = mutableListOf<String>()
    private var onDead: (() -> Unit)? = null
    private var linksOpen = 0

    private fun host() = PageHost(ctx,
        make = { c -> object : WebView(c) {
            override fun evaluateJavascript(script: String, resultCallback: ValueCallback<String>?) {
                scripts += script; resultCallback?.onReceiveValue(PageBridge.OK)
            }
        } },
        probe = { done -> probes++; done(serve) },
        keepAlive = { dead -> onDead = dead; linksOpen++; AutoCloseable { linksOpen--; onDead = null } })

    /** A proven, loaded page, as after a real load. */
    private fun provenPage(): PageHost {
        val h = host(); h.webView()
        assertEquals(1, h.loads)
        assertNull("the app's own proven load passes once", h.interceptMainFrame(Uri.parse(PageHost.PAGE_URL)))
        h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
        assertTrue(h.proven); assertEquals(1, linksOpen)
        return h
    }

    private fun ask(h: PageHost): MutableList<String> {
        val out = mutableListOf<String>()
        h.permissionRequested(object : PermissionRequest() {
            override fun getOrigin() = Uri.parse("http://127.0.0.1:8765/")
            override fun getResources() = arrayOf(RESOURCE_AUDIO_CAPTURE)
            override fun grant(resources: Array<out String>) { out += "grant" }
            override fun deny() { out += "deny" }
        })
        return out
    }

    private fun mainFrame(u: String) = object : WebResourceRequest {
        override fun getUrl() = Uri.parse(u)
        override fun isForMainFrame() = true
        override fun isRedirect() = false
        override fun hasGesture() = false
        override fun getMethod() = "GET"
        override fun getRequestHeaders() = emptyMap<String, String>()
    }

    @Before fun clean() {
        Taylor.stopped = false; Taylor.mediaOkThisProcess = true; Taylor.host = HostChannel.Unpaired
        Taylor.gate.update(GateInputs.SAFE); Taylor.facts.clear(); Taylor.dropPage()
    }
    @After fun after() { clean(); Taylor.mediaOkThisProcess = false; Taylor.pageFactory = { PageHost(it) } }

    /** M1, the lead's scenario: proven, then the squatter takes the port, then the page reloads itself. */
    @Test fun aPageReloadAfterTheProofFailsGetsNothing() {
        val h = provenPage()
        assertEquals(listOf("grant"), ask(h))
        serve = Probe.UNPROVEN
        // the page's own location.reload(): its main-frame request is refused before a byte loads
        val r: WebResourceResponse? = h.interceptMainFrame(Uri.parse(PageHost.PAGE_URL))
        assertNotNull(r); assertEquals(403, r!!.statusCode)
        idle(0)
        assertFalse(h.proven); assertFalse(h.bridged); assertEquals(0, linksOpen)
        assertEquals("re-probed, nothing loaded", 1, h.loads)
        // even if the document started anyway, it isn't proven
        h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
        assertFalse(h.proven)
        assertEquals(listOf("deny"), ask(h))
        scripts.clear()
        Taylor.facts.add("[They called you up.]")
        h.flushFacts(); idle(1_000)
        assertEquals("facts stay queued", 1, Taylor.facts.size())
        assertTrue("nothing called into the unproven page", scripts.none { it.contains("n.fact(") })
        // serve.py back and proven: the app loads afresh and delivers
        serve = Probe.PROVEN
        repeat(60) { if (h.loads < 2) idle(1_000) }        // the next retry proves it and loads
        assertEquals(2, h.loads)
        h.interceptMainFrame(Uri.parse(PageHost.PAGE_URL)); h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
        assertTrue(h.proven); assertEquals(0, Taylor.facts.size())
        idle(60_000); assertEquals("no stray second load once committed", 2, h.loads)
    }

    @Test fun pageInitiatedNavigationIsCancelledAndReproven() {
        val h = provenPage()
        val client = shadowOf(h.webView()).webViewClient!!
        assertTrue(client.shouldOverrideUrlLoading(h.webView(), mainFrame("http://127.0.0.1:8765/?again")))
        assertFalse(h.proven)
        assertTrue(client.shouldOverrideUrlLoading(h.webView(), mainFrame("http://example.com/")))
        // a second main-frame request without a fresh proven load is refused
        val h2 = provenPage()
        assertEquals(403, h2.interceptMainFrame(Uri.parse(PageHost.PAGE_URL))!!.statusCode)
        assertEquals(403, h2.interceptMainFrame(Uri.parse("http://evil.example:8765/"))!!.statusCode)
        assertEquals(403, h2.interceptMainFrame(Uri.parse("http://localhost:8765/"))!!.statusCode)
    }

    /** M1: an unexpected main-frame start never counts as proven, and the Stop bridge goes with it. */
    @Test fun onlyTheAppsOwnProvenLoadIsProven() {
        val h = provenPage()
        h.pageStarted("http://127.0.0.1:8765/other")
        assertFalse(h.proven); assertFalse(h.bridged); assertEquals(0, linksOpen)
    }

    /** M1: any main-frame start resets it, a blank or unnamed document included (no reload follows those). */
    @Test fun everyMainFrameStartResetsTheProof() {
        for (u in listOf(PageHost.BLANK, null)) {
            val h = provenPage()
            h.pageStarted(u)
            assertFalse("start of $u", h.proven); assertEquals(0, linksOpen)
            assertEquals(listOf("deny"), ask(h))
        }
    }

    /** M1: each media grant is re-proven first. */
    @Test fun grantIsReprovenFirst() {
        val h = provenPage()
        serve = Probe.DOWN
        assertEquals(listOf("deny"), ask(h))
        assertTrue("a failed re-proof unloads the page, for safety", h.unloaded); assertFalse(h.blanked)
    }

    /** M1: each fact is re-proven first. */
    @Test fun factIsReprovenFirst() {
        val h = provenPage()
        serve = Probe.UNPROVEN
        Taylor.facts.add("[They called you up.]")
        h.flushFacts()
        assertEquals(1, Taylor.facts.size())
        assertTrue(h.unloaded)
    }

    /** M1: serve.py dying mid-session is noticed through the keep-alive link: unloaded at once. */
    @Test fun aDeadServeIsNoticedByTheKeepAlive() {
        val h = provenPage()
        onDead!!.invoke()
        idle(0)
        assertTrue(h.unloaded); assertFalse(h.blanked); assertFalse(h.proven); assertEquals(0, linksOpen)
    }

    /** M1: and the proof is asked again every 10 seconds. */
    @Test fun reproofEveryTenSeconds() {
        val h = provenPage()
        val before = probes
        idle(PageHost.REPROVE_MS)
        assertEquals(before + 1, probes); assertTrue(h.proven)
        serve = Probe.UNPROVEN
        idle(PageHost.REPROVE_MS)
        assertTrue(h.unloaded)
    }

    /** M2: no Service Worker can answer a load: no network for it, an empty 403 for anything it would fetch. */
    @Test fun serviceWorkersAreBlocked() {
        var block: Boolean? = null; var files = false; var answer: ((WebResourceRequest) -> WebResourceResponse)? = null
        SwBlock.apply(object : SwBlock.Target {
            override fun blockNetworkLoads(b: Boolean) { block = b }
            override fun noFiles() { files = true }
            override fun client(a: (WebResourceRequest) -> WebResourceResponse) { answer = a }
        })
        assertEquals(true, block); assertTrue(files)
        for (u in listOf(PageHost.PAGE_URL, "http://127.0.0.1:8765/sw.js", "http://127.0.0.1:8765/api/native/prove?c=1")) {
            val r = answer!!(mainFrame(u))
            assertEquals(403, r.statusCode); assertEquals(0, r.data.available())
        }
        assertTrue(File("src/main/java/app/taylor/page/PageHost.kt").readText().contains("SwBlock.installOnce()"))
    }

    /** M2: no unproven view; S1: 127.0.0.1 only. */
    @Test fun noUnprovenViewAndNoLocalhost() {
        val src = File("src/main/java/app/taylor").walkTopDown().filter { it.extension == "kt" }.joinToString("\n") { it.readText() }
        assertFalse(src.contains("showUnproven"))
        assertFalse(PageHost.isOwnPage(Uri.parse("http://localhost:8765/")))
        assertFalse(PageHost.isOwnPage(Uri.parse("http://[::1]:8765/")))
        assertEquals(setOf("http://127.0.0.1:8765"), PageHost.StopBridge.ORIGINS)
    }

    /** S2: nothing calls into a page that isn't the proven document (except the media question). */
    @Test fun hooksOnlyIntoTheProvenDocument() {
        serve = Probe.UNPROVEN
        val h = host(); h.webView()
        val box = android.widget.FrameLayout(ctx)
        h.attach(box, "app")
        h.run(PageBridge.fact("[x]"))
        assertTrue(scripts.isEmpty())
    }

    /** Nit: a Stop that names "pause" is still a Stop. */
    @Test fun aStopNamedPauseIsAStop() {
        val sent = mutableListOf<String>()
        Taylor.host = object : HostChannel by HostChannel.Unpaired { override fun stopped(source: String) { sent += source } }
        Taylor.pageFactory = { host() }
        val h = Taylor.ensurePage(ctx); h.webView()
        h.interceptMainFrame(Uri.parse(PageHost.PAGE_URL)); h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
        scripts.clear()
        Taylor.stop(Taylor.SOURCE_PAUSE)
        assertEquals(listOf("stop-pause"), sent)
        assertTrue(scripts.any { it.contains("n.stopped(") }); assertFalse(scripts.any { it.contains("n.paused(") })
    }
}
