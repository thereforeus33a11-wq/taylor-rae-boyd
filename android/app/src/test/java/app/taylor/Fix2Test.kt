package app.taylor

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Looper
import android.webkit.WebView
import androidx.test.core.app.ApplicationProvider
import app.taylor.assist.AssistActivity
import app.taylor.gate.AppTick
import app.taylor.gate.GateInputs
import app.taylor.hands.FixedTargets
import app.taylor.hands.HandsGate
import app.taylor.hands.ImeSwap
import app.taylor.hands.NeverHis
import app.taylor.host.HostChannel
import app.taylor.page.MediaGate
import app.taylor.page.PageBridge
import app.taylor.page.PageHost
import app.taylor.service.RunState
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import java.io.File
import java.time.Duration

/** The lead's second review round (FIX2), one test or more per item. */
@RunWith(RobolectricTestRunner::class)
class Fix2Test {
    private val ctx: Context = ApplicationProvider.getApplicationContext()
    private fun idle(ms: Long) = shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms))
    private fun host() = PageHost(ctx, make = { WebView(it) }, probe = { it(app.taylor.page.Probe.PROVEN) }, keepAlive = NO_KEEPALIVE)

    @Before fun clean() {
        Taylor.pageFactory = provenPageFactory()
        Taylor.stopped = false; Taylor.mediaOkThisProcess = false; Taylor.host = HostChannel.Unpaired
        Taylor.gate.update(GateInputs.SAFE); Taylor.dropPage()
    }
    @After fun after() { clean(); Taylor.pageFactory = { PageHost(it) } }

    /** 1: an exported door started by another app never lifts a Stop; the owner's own button does. */
    @Test fun onlyTheOwnerLiftsAStop() {
        Taylor.stopped = true
        val assist = Intent(Intent.ACTION_ASSIST).setComponent(ComponentName(ctx, AssistActivity::class.java))
        Robolectric.buildActivity(AssistActivity::class.java, assist).setup()
        val voice = Intent(Intent.ACTION_VOICE_COMMAND).setComponent(ComponentName(ctx, AssistActivity::class.java))
        Robolectric.buildActivity(AssistActivity::class.java, voice).setup()
        assertTrue(Taylor.stopped)
        val main = Robolectric.buildActivity(MainActivity::class.java,
            Intent().setComponent(ComponentName(ctx, MainActivity::class.java))).setup()
        main.pause().resume()
        assertTrue("resume isn't an owner action", Taylor.stopped)
        assertTrue(RunState(ctx).stopped)
        main.get().bringBack()
        assertFalse(Taylor.stopped)
        main.pause().stop().destroy()
    }

    /** 2: the role pickers live in the permission controller; no gesture lands there, with or without a title. */
    @Test fun permissionControllerIsBlocked() {
        val open = GateInputs(hands = true, realScreen = true, appAllowlist = false, settingsLook = false,
            apps = FixedTargets.WHOLLY_BLOCKED.associateWith { AppTick.HIS })
        for (p in listOf("com.android.permissioncontroller", "com.google.android.permissioncontroller")) {
            assertTrue(FixedTargets.blocks(p, null, null))
            assertTrue(FixedTargets.blocks(p, "com.android.permissioncontroller.role.ui.DefaultAppActivity", "Digital assistant app"))
            assertFalse(HandsGate.mayGesture(open, 0, false, p, p, emptySet(), null, null))
        }
        // the class and title are required: the source never defaults them
        val gate = File("src/main/java/app/taylor/hands/HandsGate.kt").readText()
        assertTrue(gate.contains("frontClass: String?, frontTitle: String?,"))
        assertFalse(gate.contains("frontClass: String? ="))
    }

    /** 3: all of Termux's add-ons, and the paired browser survives the process. */
    @Test fun termuxAddOnsAndThePairedBrowserIsKept() {
        for (p in listOf("com.termux.styling", "com.termux.tasker", "com.termux.window", "com.termux.x11"))
            assertTrue(p, NeverHis.contains(p))
        NeverHis.pairedBrowser = "org.example.browser"
        assertEquals("org.example.browser", RunState(ctx).pairedBrowser)
        NeverHis.restore(null)
        assertFalse(NeverHis.contains("org.example.browser"))
        Taylor.init(ctx)                      // a new process
        assertTrue(NeverHis.contains("org.example.browser"))
        NeverHis.pairedBrowser = null
        assertNull(RunState(ctx).pairedBrowser)
    }

    /** 4: Pause quiets media, paired or not. */
    @Test fun pauseQuietsMedia() {
        val both = MediaGate.Ask(true, true); val none = MediaGate.Ask(false, false)
        assertEquals(none, MediaGate.allowed(both, true, false, true, false, GateInputs(paused = true), true))
        assertEquals(none, MediaGate.allowed(both, true, false, true, true, GateInputs(paused = true, ears = true, eyes = true), false))
        val h = Taylor.ensurePage(ctx)
        h.webView(); h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
        Taylor.pause("tile")
        idle(PageHost.STOP_CONFIRM_MS)
        assertTrue(h.blanked)
    }

    /** 5: the bridge acts only on "stop" from the top frame of his own page; the confirm is a question. */
    @Test fun stopBridgeOnlyFromHisTopFrame() {
        val own = Uri.parse("http://127.0.0.1:8765")
        assertTrue(PageHost.StopBridge.accept("stop", own, true))
        assertFalse(PageHost.StopBridge.accept("stop", own, false))                          // a subframe
        assertFalse(PageHost.StopBridge.accept("stop", Uri.parse("http://evil.example:8765"), true))
        assertFalse(PageHost.StopBridge.accept("stop", Uri.parse("https://127.0.0.1:8765"), true))
        assertFalse(PageHost.StopBridge.accept("go", own, true))
        assertFalse(PageHost.StopBridge.accept(null, own, true))
        PageHost.StopBridge.onMessage("stop", own, false); idle(0)
        assertFalse(Taylor.stopped)
        assertEquals(setOf("http://127.0.0.1:8765"), PageHost.StopBridge.ORIGINS)
        assertTrue(PageBridge.MEDIA_ENDED.contains("n.mediaEnded()===true"))
        assertTrue(PageBridge.MEDIA_ENDED.endsWith("return 'live';})();"))
        // no JS interface on any frame any more
        assertFalse(File("src/main/java/app/taylor/page/PageHost.kt").readText().contains("addJavascriptInterface"))
    }

    /** 6: an owner call-up within the confirm window cancels the pending unload; nothing reloads while stopped. */
    @Test fun callUpCancelsThePendingUnloadAndStoppedNeverAutoReloads() {
        val h = Taylor.ensurePage(ctx)
        h.webView(); h.pageStarted(PageHost.PAGE_URL); h.pageFinished(PageHost.PAGE_URL)
        h.stopMedia("tile")
        idle(PageHost.STOP_CONFIRM_MS / 2)
        Taylor.ownerCallUp(ctx)
        idle(5_000)
        assertFalse(h.blanked)

        val g = host(); g.webView()
        assertEquals(1, g.loads)
        Taylor.stopped = true
        g.mainFrameError(); idle(60_000)
        assertEquals(1, g.loads)
        g.rendererGone(); idle(60_000)
        assertEquals("rebuilt but not loaded while stopped", 1, g.loads)
        assertTrue(g.blanked)
        Taylor.stopped = false
        g.reloadIfBlanked()
        assertEquals(2, g.loads)
    }

    /** 7: the Stop mark is written with commit. */
    @Test fun stopMarkIsCommitted() {
        val src = File("src/main/java/app/taylor/service/RunState.kt").readText()
        assertTrue(src.contains("p.edit(commit = true) { putBoolean(\"stopped\", v) }"))
    }

    /** 9: a stale saved keyboard never pulls the owner back from a third keyboard they picked. */
    @Test fun staleOwnerKeyboardIsDropped() {
        val store = object : ImeSwap.Store { override var ownerIme: String? = "old/.Ime" }
        var cur: String? = "third/.Ime"
        var switched = 0
        val s = ImeSwap(store, { cur }, { cur = it; switched++; true }, "app.taylor/.keyboard.TaylorKeyboard")
        assertFalse(s.switchBack().switched)
        assertEquals(0, switched); assertEquals("third/.Ime", cur); assertNull(store.ownerIme)
        // still his keyboard in: back to the saved one
        store.ownerIme = "old/.Ime"; cur = "app.taylor/.keyboard.TaylorKeyboard"
        assertTrue(s.switchBack().switched); assertEquals("old/.Ime", cur)
    }
}
