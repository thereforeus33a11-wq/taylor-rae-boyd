package app.taylor

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Looper
import android.webkit.PermissionRequest
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.widget.FrameLayout
import androidx.test.core.app.ApplicationProvider
import app.taylor.gate.GateInputs
import app.taylor.host.HostChannel
import app.taylor.page.PageBridge
import app.taylor.page.PageHost
import app.taylor.page.Probe
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import java.time.Duration

@RunWith(RobolectricTestRunner::class)
class PageHostTest {
    private val app: Context = ApplicationProvider.getApplicationContext()
    private val made = mutableListOf<WebView>()
    private var up = true
    private var probes = 0
    private fun host() = PageHost(app, make = { ctx -> WebView(ctx).also { made += it } },
        probe = { done -> probes++; done(if (up) Probe.PROVEN else Probe.DOWN) }, keepAlive = NO_KEEPALIVE)
    private fun idle(ms: Long = 0) = shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms))

    @Before fun clean() { Taylor.pageFactory = provenPageFactory(); Taylor.dropPage(); Taylor.stopped = false; Taylor.mediaOkThisProcess = false; Taylor.host = HostChannel.Unpaired; Taylor.gate.update(GateInputs.SAFE) }
    @After fun after() { clean(); Taylor.pageFactory = { PageHost(it) } }

    /** Device check 10's unit half: ten moves each way, one web view, one load. */
    @Test fun movingBetweenWindowsNeverReloads() {
        val h = host()
        val activity = Robolectric.buildActivity(Activity::class.java).setup().get()
        val appBox = FrameLayout(activity)
        val sessionBox = FrameLayout(app)
        repeat(10) {
            h.attach(appBox, "app")
            assertSame(appBox, h.webView().parent); assertEquals("app", h.holder)
            h.attach(sessionBox, "session")
            assertSame(sessionBox, h.webView().parent); assertEquals(0, appBox.childCount)
        }
        h.detach(sessionBox)
        assertNull(h.webView().parent)
        h.attach(appBox, "app")
        assertEquals(1, made.size)
        assertEquals(1, h.loads)
        assertEquals(PageHost.PAGE_URL, shadowOf(h.webView()).lastLoadedUrl)
    }

    @Test fun attachingTwiceToTheSameBoxIsANoop() {
        val h = host(); val box = FrameLayout(app)
        h.attach(box, "app"); h.attach(box, "app")
        assertEquals(1, box.childCount); assertEquals(1, h.loads)
    }

    @Test fun detachFromAnotherBoxLeavesItAlone() {
        val h = host(); val a = FrameLayout(app); val b = FrameLayout(app)
        h.attach(a, "app"); h.detach(b)
        assertSame(a, h.webView().parent)
    }

    /** Review S13 and S7: nothing loads until serve.py answers; then it loads once, with backoff in between. */
    @Test fun waitsForServeWithBackoff() {
        up = false
        val h = host(); h.webView()
        assertEquals(0, h.loads); assertEquals(1, probes)
        idle(999); assertEquals(1, probes)
        idle(1); assertEquals(2, probes)          // 1 s
        idle(2_000); assertEquals(3, probes)      // then 2 s
        up = true
        idle(4_000); assertEquals(4, probes)
        assertEquals(1, h.loads)
        assertEquals(PageHost.PAGE_URL, shadowOf(h.webView()).lastLoadedUrl)
    }

    @Test fun mainFrameErrorRetries() {
        val h = host(); h.webView()
        assertEquals(1, h.loads)
        h.mainFrameError()
        idle(1_000)
        assertEquals(2, h.loads)
    }

    /** Review M1: Stop with no hook in the page leaves no page holding media. */
    @Test fun stopWithNoHookBlanksThePage() {
        val h = host(); h.webView(); h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
        h.stopMedia("notification")
        idle(PageHost.STOP_CONFIRM_MS - 1)
        assertFalse(h.blanked)
        idle(1)
        assertTrue(h.blanked)
        assertEquals(PageHost.BLANK, shadowOf(h.webView()).lastLoadedUrl)
        // it stays blank (no reload, no retry) until the owner opens him or calls him up
        idle(60_000); assertEquals(1, h.loads)
        h.reloadIfBlanked()
        assertFalse(h.blanked); assertEquals(2, h.loads)
    }

    @Test fun lockBlanksAtOnce() {
        val h = host(); h.webView(); h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
        h.stopMedia("lock")
        assertTrue(h.blanked)
        assertEquals(PageHost.BLANK, shadowOf(h.webView()).lastLoadedUrl)
    }

    @Test fun aPageStopIsCheckedButNotSentBack() {
        val h = Taylor.ensurePage(app)
        try {
            h.webView(); h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
            PageHost.StopBridge.onMessage("stop", Uri.parse("http://127.0.0.1:8765"), true); idle(0)
            assertTrue(Taylor.stopped)
            // a page Stop isn't sent back to the page, but the page is still asked whether its tracks ended
            assertEquals(PageBridge.MEDIA_ENDED, shadowOf(h.webView()).lastEvaluatedJavascript)
            idle(1_000)
            assertTrue("no answer: unloaded", h.blanked)
            Taylor.ownerCallUp(app)
            assertFalse(Taylor.stopped); assertFalse(h.blanked)
        } finally { Taylor.dropPage() }
    }

    /** Review S12: a dead renderer is rebuilt into the same window; the process lives on. */
    @Test fun rendererGoneRebuildsInPlace() {
        val h = host(); val box = FrameLayout(app)
        h.attach(box, "session")
        assertTrue(h.rendererGone())
        assertEquals(2, made.size); assertEquals(1, h.rebuilds)
        assertSame(box, made[1].parent); assertEquals(1, box.childCount)
        assertEquals("session", h.holder); assertEquals(2, h.loads)
    }

    private fun permission(origin: String, vararg res: String): Pair<PermissionRequest, MutableList<String>> {
        val out = mutableListOf<String>()
        val r = object : PermissionRequest() {
            override fun getOrigin() = Uri.parse(origin)
            override fun getResources() = arrayOf(*res)
            override fun grant(resources: Array<out String>) { out += resources.map { "grant:$it" } }
            override fun deny() { out += "deny" }
        }
        return r to out
    }

    private fun chrome(h: PageHost): WebChromeClient = shadowOf(h.webView()).webChromeClient!!

    @Test fun mediaFollowsTheGateAndStop() {
        val h = host(); h.webView(); h.pageStarted(PageHost.PAGE_URL)
        val a = PermissionRequest.RESOURCE_AUDIO_CAPTURE; val v = PermissionRequest.RESOURCE_VIDEO_CAPTURE
        var (r, out) = permission("http://127.0.0.1:8765/", a, v)
        chrome(h).onPermissionRequest(r); assertEquals(listOf("deny"), out)            // unpaired, no OK
        Taylor.mediaOkThisProcess = true
        permission("http://127.0.0.1:8765/", a, v).let { (r2, o2) -> chrome(h).onPermissionRequest(r2); assertEquals(listOf("grant:$a", "grant:$v"), o2) }
        permission("http://evil.example:8765/", a).let { (r2, o2) -> chrome(h).onPermissionRequest(r2); assertEquals(listOf("deny"), o2) }
        Taylor.stopped = true
        permission("http://127.0.0.1:8765/", a).let { (r2, o2) -> chrome(h).onPermissionRequest(r2); assertEquals(listOf("deny"), o2) }
        Taylor.stopped = false
        Taylor.host = object : HostChannel by HostChannel.Unpaired { override val paired = true }
        Taylor.gate.update(GateInputs(ears = true, eyes = false))
        permission("http://127.0.0.1:8765/", a, v).let { (r2, o2) -> chrome(h).onPermissionRequest(r2); assertEquals(listOf("grant:$a"), o2) }
    }

    /** Review S14: with no activity to pick a file, the page's request is cancelled, never left hanging. */
    @Test fun fileChooserCancelsWithoutAnActivity() {
        PageHost.fileChooser = null
        val h = host()
        var got: Array<Uri>? = arrayOf(Uri.EMPTY); var called = false
        val cb = ValueCallback<Array<Uri>> { called = true; got = it }
        val params = object : WebChromeClient.FileChooserParams() {
            override fun getMode() = MODE_OPEN
            override fun getAcceptTypes() = arrayOf("*/*")
            override fun isCaptureEnabled() = false
            override fun getTitle(): CharSequence? = null
            override fun getFilenameHint(): String? = null
            override fun createIntent() = Intent(Intent.ACTION_GET_CONTENT)
        }
        assertTrue(chrome(h).onShowFileChooser(h.webView(), cb, params))
        assertTrue(called); assertNull(got)
        h.pageStarted(PageHost.PAGE_URL)
        var handed: Intent? = null
        PageHost.fileChooser = { _, i -> handed = i; true }
        called = false
        chrome(h).onShowFileChooser(h.webView(), cb, params)
        assertFalse(called); assertEquals(Intent.ACTION_GET_CONTENT, handed?.action)
        PageHost.fileChooser = null
    }

    @Test fun ownPageOnly() {
        assertTrue(PageHost.isOwnPage(Uri.parse("http://127.0.0.1:8765/")))
        assertFalse("localhost may resolve to ::1 (FIX4 S1)", PageHost.isOwnPage(Uri.parse("http://localhost:8765/x")))
        assertFalse(PageHost.isOwnPage(Uri.parse("https://127.0.0.1:8765/")))
        assertFalse(PageHost.isOwnPage(Uri.parse("http://127.0.0.1:8080/")))
        assertFalse(PageHost.isOwnPage(Uri.parse("http://example.com:8765/")))
        assertFalse(PageHost.isOwnPage(null))
    }

    @Test fun bridgeQuotesItsArgumentAndAnswers() {
        val s = PageBridge.fact("[a \"b\" </script> \n c]")
        assertTrue(s.contains("n.fact(\"[a \\\"b\\\" <\\/script> \\n c]\");return 'ok';"))
        assertTrue(s.startsWith("(function(){var n=window.__taylor&&window.__taylor.native;"))
        assertTrue(s.endsWith("return 'none';})();"))
        assertTrue(PageBridge.stopped("tile").contains("typeof n.stopped==='function'"))
    }
}
