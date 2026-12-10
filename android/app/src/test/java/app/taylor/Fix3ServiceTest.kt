package app.taylor

import android.content.Context
import android.content.Intent
import android.widget.FrameLayout
import androidx.test.core.app.ApplicationProvider
import app.taylor.gate.GateInputs
import app.taylor.service.TaylorService
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner

/** FIX3 N5: with no window and no service, his page is never left running. */
@RunWith(RobolectricTestRunner::class)
class Fix3ServiceTest {
    private val ctx: Context = ApplicationProvider.getApplicationContext()

    @Before fun clean() { Taylor.stopped = false; Taylor.gate.update(GateInputs.SAFE); Taylor.dropPage(); Taylor.serviceUp = false }
    @After fun after() = clean()

    private fun startService() = Robolectric.buildService(TaylorService::class.java).create().startCommand(0, 1)

    /** (a) A window holds the page when the service is destroyed; when it lets go, the page is dropped. */
    @Test fun destroyedServiceThenDetachDropsThePage() {
        val svc = startService()
        assertTrue(Taylor.serviceUp)
        val box = FrameLayout(ctx)
        Taylor.page!!.attach(box, "app")
        svc.destroy()
        assertFalse(Taylor.serviceUp)
        assertNotNull("kept while a window shows it", Taylor.page)
        Taylor.page!!.detach(box)
        assertNull(Taylor.page)
    }

    private fun closeThen(destroyFirst: Boolean) {
        val svc = startService()
        val box = FrameLayout(ctx)
        val page = Taylor.page!!
        page.attach(box, "app")
        svc.withIntent(Intent(ctx, TaylorService::class.java).setAction(TaylorService.ACTION_CLOSE)).startCommand(0, 2)
        assertTrue("Close unloads the page at once", page.blanked)
        if (destroyFirst) { svc.destroy(); page.detach(box) } else { page.detach(box); svc.destroy() }
        assertNull("dropped (destroy first = $destroyFirst)", Taylor.page)
    }

    /** (b) Close Taylor, in either order of the service's onDestroy and the activity's onPause. */
    @Test fun closeDropsThePageWhenTheServiceGoesFirst() = closeThen(true)
    @Test fun closeDropsThePageWhenTheActivityGoesFirst() = closeThen(false)

    /** (c) The system stops the service while the call-up window shows the page; closing the window drops it. */
    @Test fun callUpWindowClosingAfterTheServiceDrops() {
        val svc = startService()
        val session = FrameLayout(ctx)
        Taylor.page!!.attach(session, "session")
        svc.destroy()
        assertNotNull(Taylor.page)
        Taylor.page!!.detach(session)      // what SessionView.releasePage does on hide
        assertNull(Taylor.page)
    }

    /** With the service up, letting go of the page keeps it running (decision 14). */
    @Test fun serviceUpKeepsAPageNoWindowHolds() {
        startService()
        val box = FrameLayout(ctx)
        Taylor.page!!.attach(box, "app")
        Taylor.page!!.detach(box)
        assertNotNull(Taylor.page)
    }
}
