package app.taylor

import app.taylor.gate.GateHolder
import app.taylor.host.HostChannel
import app.taylor.page.PageHost

/** The app's shared parts. One process, one copy. */
object Taylor {
    val gate = GateHolder()
    @Volatile var host: HostChannel = HostChannel.Unpaired
    /** Set by his foreground service while it runs; the one web view his page lives in. */
    // It holds the application context, and an activity's only while that activity shows the page (decision 14).
    @android.annotation.SuppressLint("StaticFieldLeak")
    @Volatile var page: PageHost? = null
    /** A Stop that hasn't been lifted. A new drive (slice 1's session loop) clears it. */
    @Volatile var stopped = false

    /** Anything that must go quiet at once on Stop or Pause: the hands service, the session window. */
    interface Stoppable { fun stopNow(source: String) }
    private val stoppables = java.util.concurrent.CopyOnWriteArraySet<Stoppable>()
    fun register(s: Stoppable) { stoppables += s }
    fun unregister(s: Stoppable) { stoppables -= s }

    /** FIXED 2: Stop acts in the app first, then tells the page and the server. */
    fun stop(source: String) = Stopper(stoppables.toList(), { page?.run(app.taylor.page.PageBridge.stopped(source)) },
        { host.stopped(source) }).stop(source).also { stopped = true }

    /**
     * The owner called him up (4.1): that is an owner touch, so any drive stops first, then the call-up starts clean.
     * Without this, one Stop (a screen lock) would leave every later call-up deaf and blind.
     */
    fun ownerCallUp(caller: Stoppable? = null) {
        Stopper(stoppables.filter { it !== caller }, {}, {}).stop("callup")
        stopped = false
    }

    /** Pause: the gate reads paused here at once, then the server hears. */
    fun pause(source: String) {
        gate.pauseLocally()
        stoppables.forEach { it.stopNow("pause") }
        host.paused(source)
    }

    fun fact(text: String) { page?.run(app.taylor.page.PageBridge.fact(text)) }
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
