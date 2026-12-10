package app.taylor

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.webkit.ValueCallback
import androidx.test.core.app.ApplicationProvider
import app.taylor.gate.GateInputs
import app.taylor.page.PageHost
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf

/** FIX4 addendum: S5 (a file picker with the service down) and S6 (a way back after Pause or Close). */
@RunWith(RobolectricTestRunner::class)
class Fix4AddendumTest {
    private val ctx: Context = ApplicationProvider.getApplicationContext()

    @Before fun clean() {
        Taylor.pageFactory = provenPageFactory()
        Taylor.dropPage(); Taylor.stopped = false; Taylor.serviceUp = false; Taylor.gate.update(GateInputs.SAFE)
    }
    @After fun after() { Taylor.dropPage(); Taylor.stopped = false; Taylor.pageFactory = { PageHost(it) }; PageHost.fileChooser = null }

    /** S5: service down, his page open a file picker; its answer reaches a live page through pause and stop. */
    @Test fun filePickerAnswerReachesALivePageWithTheServiceDown() {
        val ctl = Robolectric.buildActivity(MainActivity::class.java).setup()
        val act = ctl.get()
        act.showPage()
        val page = Taylor.page!!
        var got: Array<Uri>? = null
        val cb = ValueCallback<Array<Uri>> { got = it }
        assertTrue(PageHost.fileChooser!!(cb, Intent(Intent.ACTION_GET_CONTENT)))
        ctl.pause().stop()                                   // the picker covers his app
        assertSame("the page outlives the picker", page, Taylor.page)
        val started = shadowOf(act).nextStartedActivityForResult
        shadowOf(act).receiveResult(started.intent, Activity.RESULT_OK, Intent().setData(Uri.parse("content://x/papers.json")))
        assertEquals(listOf(Uri.parse("content://x/papers.json")), got?.toList())
        assertSame("still the same live page after the answer", page, Taylor.page)
    }

    /** S5: with no picker out, stopping lets go of the page, and with the service down it is dropped. */
    @Test fun stopWithoutAPickerDropsThePageWhenTheServiceIsDown() {
        val ctl = Robolectric.buildActivity(MainActivity::class.java).setup()
        ctl.get().showPage()
        assertNotNull(Taylor.page)
        ctl.pause().stop()
        assertNull(Taylor.page)
        ctl.destroy()
    }

    /** S5: only paused (a dialog over it): the page stays. */
    @Test fun onlyPausedKeepsThePage() {
        val ctl = Robolectric.buildActivity(MainActivity::class.java).setup()
        ctl.get().showPage()
        val page = Taylor.page
        ctl.pause()
        assertSame(page, Taylor.page)
        ctl.stop().destroy()
    }

    /** S6: after a Pause that unloaded the page, Bring him back shows and brings him back through a fresh probe. */
    @Test fun bringBackAfterPause() {
        val ctl = Robolectric.buildActivity(MainActivity::class.java).setup()
        val act = ctl.get()
        act.showPage()
        val page = Taylor.page!!
        val loads = page.loads
        Taylor.pause("tile")
        assertTrue(page.blanked); assertFalse("a pause isn't a Stop", Taylor.stopped)
        assertTrue(act.backShown)
        act.bringBack()
        assertFalse(page.blanked); assertEquals(loads + 1, page.loads); assertFalse(act.backShown)
        ctl.pause().stop().destroy()
    }

    /** S6: after Close unloaded the page (or with no page at all), the same way back. */
    @Test fun bringBackAfterClose() {
        val ctl = Robolectric.buildActivity(MainActivity::class.java).setup()
        val act = ctl.get()
        act.showPage()
        Taylor.page!!.hardStop()                               // what ACTION_CLOSE does first
        ctl.pause().resume()
        assertTrue(act.backShown)
        val page = Taylor.page!!
        val loads = page.loads
        act.bringBack()
        assertFalse(page.blanked); assertEquals(loads + 1, page.loads)
        Taylor.dropPage()
        act.updateBack()
        assertTrue("no page at all: the way back shows", act.backShown)
        act.bringBack()
        assertNotNull(Taylor.page)
        ctl.pause().stop().destroy()
    }
}
