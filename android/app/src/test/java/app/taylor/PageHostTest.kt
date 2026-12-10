package app.taylor

import android.content.Context
import android.webkit.WebView
import android.widget.FrameLayout
import androidx.test.core.app.ApplicationProvider
import app.taylor.page.PageBridge
import app.taylor.page.PageHost
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import android.app.Activity
import android.net.Uri

@RunWith(RobolectricTestRunner::class)
class PageHostTest {
    private val app: Context = ApplicationProvider.getApplicationContext()

    /** Device check 10's unit half: ten moves each way, one web view, one load. */
    @Test fun movingBetweenWindowsNeverReloads() {
        val made = mutableListOf<WebView>()
        val host = PageHost(app) { ctx -> WebView(ctx).also { made += it } }
        val activity = Robolectric.buildActivity(Activity::class.java).setup().get()
        val appBox = FrameLayout(activity)
        val sessionBox = FrameLayout(app)
        repeat(10) {
            host.attach(appBox, "app")
            assertSame(appBox, host.webView().parent); assertEquals("app", host.holder)
            host.attach(sessionBox, "session")
            assertSame(sessionBox, host.webView().parent); assertEquals(0, appBox.childCount)
        }
        host.detach(sessionBox)
        assertNull(host.webView().parent)
        host.attach(appBox, "app")
        assertEquals(1, made.size)
        assertEquals(1, host.loads)
        assertEquals(PageHost.PAGE_URL, shadowOf(host.webView()).lastLoadedUrl)
    }

    @Test fun attachingTwiceToTheSameBoxIsANoop() {
        val host = PageHost(app) { WebView(it) }
        val box = FrameLayout(app)
        host.attach(box, "app"); host.attach(box, "app")
        assertEquals(1, box.childCount); assertEquals(1, host.loads)
    }

    @Test fun detachFromAnotherBoxLeavesItAlone() {
        val host = PageHost(app) { WebView(it) }
        val a = FrameLayout(app); val b = FrameLayout(app)
        host.attach(a, "app"); host.detach(b)
        assertSame(a, host.webView().parent)
    }

    @Test fun ownPageOnly() {
        assertTrue(PageHost.isOwnPage(Uri.parse("http://127.0.0.1:8765/")))
        assertTrue(PageHost.isOwnPage(Uri.parse("http://localhost:8765/x")))
        assertFalse(PageHost.isOwnPage(Uri.parse("https://127.0.0.1:8765/")))
        assertFalse(PageHost.isOwnPage(Uri.parse("http://127.0.0.1:8080/")))
        assertFalse(PageHost.isOwnPage(Uri.parse("http://example.com:8765/")))
        assertFalse(PageHost.isOwnPage(null))
    }

    @Test fun bridgeQuotesItsArgument() {
        val s = PageBridge.fact("[a \"b\" </script> \n c]")
        assertTrue(s.contains("n.fact(\"[a \\\"b\\\" <\\/script> \\n c]\")"))
        assertTrue(s.startsWith("(function(){var n=window.__taylor&&window.__taylor.native;"))
        assertTrue(PageBridge.stopped("tile").contains("typeof n.stopped==='function'"))
    }
}
