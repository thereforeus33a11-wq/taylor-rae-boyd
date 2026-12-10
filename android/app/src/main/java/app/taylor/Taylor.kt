package app.taylor

import android.content.Context
import android.os.Handler
import android.os.Looper
import app.taylor.gate.GateHolder
import app.taylor.host.HostChannel
import app.taylor.page.FactQueue
import app.taylor.page.PageHost
import app.taylor.service.RunState

/** The app's shared parts. One process, one copy. */
object Taylor {
    val gate = GateHolder()
    @Volatile var host: HostChannel = HostChannel.Unpaired

    // It holds the application context, and an activity's only while that activity shows the page (decision 14).
    @android.annotation.SuppressLint("StaticFieldLeak")
    @Volatile private var pageHost: PageHost? = null
    /** The one web view his page lives in, if it has been made. */
    val page: PageHost? get() = pageHost

    @android.annotation.SuppressLint("StaticFieldLeak")
    private var runState: RunState? = null

    /**
     * A Stop that hasn't been lifted. Set before any stop handler runs; kept in RunState so it survives the process.
     * Cleared only by the owner: calling him up, opening his app, or (slice 1) starting a new drive.
     */
    @Volatile var stopped = false
        set(v) { field = v; runState?.stopped = v }

    /**
     * The owner's OK, for this process only, for his page to use the mic and camera while the app can't read the
     * house's Ears and Eyes switches (until pairing, hands slice 2). See page/MediaGate.
     */
    @Volatile var mediaOkThisProcess = false

    /** His foreground service is running (set by TaylorService). With it down, a page no window holds is dropped. */
    @Volatile var serviceUp = false

    @android.annotation.SuppressLint("StaticFieldLeak")
    private var linkStore: app.taylor.page.ServeLink.KeyStore? = null
    /** The link to his serve.py (pairing and proof). */
    fun link(): app.taylor.page.ServeLink = app.taylor.page.ServeLink(linkStore ?: error("Taylor.init not run"))

    /** Facts for his page, held until the page's hook confirms each one. */
    val facts = FactQueue()

    /** Called once from TaylorApp. */
    fun init(ctx: Context) {
        val rs = RunState(ctx.applicationContext)
        runState = rs
        linkStore = app.taylor.page.ServeLink.prefsStore(ctx.applicationContext)
        stopped = rs.stopped
        app.taylor.hands.NeverHis.onChange = null
        app.taylor.hands.NeverHis.restore(rs.pairedBrowser)
        app.taylor.hands.NeverHis.onChange = { rs.pairedBrowser = it }
        // Decision 9 reads what Hands and Ears were when the phone went down: keep them as they change.
        gate.listen { g -> rs.handsWasOn = g.hands; rs.earsWasOn = g.ears }
    }

    /** The one PageHost, made on first use by whichever of his windows or his service asks first (one owner, here). */
    fun ensurePage(ctx: Context): PageHost =
        pageHost ?: synchronized(this) { pageHost ?: pageFactory(ctx.applicationContext).also { pageHost = it } }

    /** How the one PageHost is made; tests swap in a fake serve.py. */
    @Volatile internal var pageFactory: (Context) -> PageHost = { PageHost(it) }

    /** Unloads and drops the page: tracks end (hardStop), timers stop, the web view is destroyed. */
    fun dropPage() = synchronized(this) {
        pageHost?.let { runCatching { it.hardStop() }; runCatching { it.pauseTimers() }; it.destroy() }
        pageHost = null
    }

    /** Anything that must go quiet at once on Stop or Pause: the hands service, the session window. */
    interface Stoppable { fun stopNow(source: String) }
    private val stoppables = java.util.concurrent.CopyOnWriteArraySet<Stoppable>()
    fun register(s: Stoppable) { stoppables += s }
    fun unregister(s: Stoppable) { stoppables -= s }

    private val main = Handler(Looper.getMainLooper())
    private fun onMain(r: () -> Unit) { if (Looper.myLooper() == Looper.getMainLooper()) r() else main.post(r) }

    /**
     * FIXED 2: Stop acts in the app first (the mark, then every local part), then quiets his page (it must answer
     * that its tracks ended, or it is unloaded; always unloaded on "lock"), then tells the server. A Stop from the
     * page itself isn't sent back to the page, but the page is still checked.
     */
    fun stop(source: String) {
        // "pause" is reserved for Pause: a Stop that names it is still a Stop (FIX4 nit)
        val src = if (source == SOURCE_PAUSE) "stop-$source" else source
        stopped = true
        onMain {
            Stopper(stoppables.toList(),
                { page?.stopMedia(src) },
                { host.stopped(src) }).stop(src)
        }
    }

    /**
     * An owner touch (4.1): the long press (TaylorSession.onShow, which only the system can start) or the owner's
     * own button in his app (Bring him back, Wake him). Never from an exported door another app can open
     * (AssistActivity, a plain MainActivity resume): those show the page but leave a Stop in place (review FIX2 1).
     * Any drive stops first (not the caller), then the Stop mark clears and a blanked page comes back.
     */
    fun ownerCallUp(ctx: Context, caller: Stoppable? = null) {
        Stopper(stoppables.filter { it !== caller }, {}, {}).stop("callup")
        stopped = false
        ensurePage(ctx).reloadIfBlanked()
    }

    /** Pause: the gate reads paused here at once, then the server hears. */
    fun pause(source: String) {
        gate.pauseLocally()
        onMain {
            stoppables.forEach { runCatching { it.stopNow("pause") } }
            page?.stopMedia(SOURCE_PAUSE)
            host.paused(source)
        }
    }

    /** A fact for his page. Held until the page confirms it; [onDelivered] runs once it has. */
    fun fact(text: String, onDelivered: (() -> Unit)? = null, fn: String = "fact") {
        facts.add(text, onDelivered, fn)
        onMain { page?.flushFacts() }
    }

    const val SOURCE_PAGE = "page"
    const val SOURCE_PAUSE = "pause"
}

/** Stop in order: every local part first, then the page, then the server. Returns the order it ran in. */
class Stopper(
    private val locals: List<Taylor.Stoppable>,
    private val tellPage: () -> Unit,
    private val tellServer: () -> Unit,
) {
    fun stop(source: String): List<String> {
        val order = mutableListOf<String>()
        for (s in locals) { runCatching { s.stopNow(source) }; order += "local" }
        runCatching(tellPage); order += "page"
        runCatching(tellServer); order += "server"
        return order
    }
}
