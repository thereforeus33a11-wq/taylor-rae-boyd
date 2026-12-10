package app.taylor.page

import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.content.MutableContextWrapper
import android.graphics.Bitmap
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.View
import android.view.ViewGroup
import android.webkit.ConsoleMessage
import android.webkit.PermissionRequest
import android.webkit.RenderProcessGoneDetail
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import app.taylor.Taylor
import app.taylor.check.DeviceChecks
import java.io.ByteArrayInputStream
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.atomic.AtomicBoolean

/**
 * Decision 14: his page lives in one web view, made once on a MutableContextWrapper and moved into whichever of his
 * windows is showing (his app's activity or the session window). Moving never reloads it. With no window showing,
 * its timers keep running.
 *
 * **Held to the proof (review FIX3 N1, FIX4 M1, M2).** The web view loads his page only after his serve.py proves
 * itself (ServeLink), and "proven" belongs to that one document:
 * - every main-frame request the app didn't start itself (a reload, a link, `location.href`) is refused before any
 *   byte loads, and the app probes again and loads afresh;
 * - every main-frame start that isn't that exact proven load clears "proven" and removes the Stop bridge;
 * - each media grant and each fact is re-proven first;
 * - while a proven page is up, a keep-alive link notices a dead serve.py within about a second, and the proof is
 *   asked again every [REPROVE_MS]; anything but PROVEN unloads the page (hardStop).
 * Unpaired or unproven, nothing loads at all: his app shows its own screen instead. Service Workers are blocked.
 *
 * A Stop quiets it through the page's hook (asked whether its tracks ended), or unloads it; it comes back only on an
 * owner touch.
 */
class PageHost(
    private val appContext: Context,
    private val url: String = PAGE_URL,
    private val make: (Context) -> WebView = { ctx -> WebView(ctx) },
    /** Is his serve.py up, and did it prove itself (ServeLink)? Answers on the main thread. */
    private val probe: (done: (Probe) -> Unit) -> Unit = ::probeLink,
    /** Opens the keep-alive link; [onDead] runs (any thread) when it breaks. Closing it never calls [onDead]. */
    private val keepAlive: (onDead: () -> Unit) -> AutoCloseable = ::keepAliveLink,
    /** The X-Taylor-Link value for the proven load (FIX7 3'); null sends none. */
    private val linkHeader: () -> String? = { runCatching { Taylor.link().pageHeader() }.getOrNull() },
) {
    private val wrapper = MutableContextWrapper(appContext)
    private val main = Handler(Looper.getMainLooper())
    private var view: WebView? = null
    private var container: ViewGroup? = null
    private var waitMs = FIRST_WAIT_MS
    private var probing = false
    private var flushing = false
    private val loadToken = Any()
    private val stopToken = Any()
    private val watchToken = Any()
    private val commitToken = Any()
    private var link: AutoCloseable? = null
    /** The keep-alive link broke; set on the link's own thread, before main hears (FIX5 F3). Reset only by a new proof. */
    private val dead = AtomicBoolean(false)
    /** A proven load is armed or its document is proven: subresource requests may pass (read off the main thread). */
    private val armedOrProven = AtomicBoolean(false)
    /** Set just before the app's own proven loadUrl; the next main-frame request may pass, once. */
    private val allowNextMainFrame = AtomicBoolean(false)
    /** The next main-frame start is the app's own proven load. */
    private var expectProvenStart = false
    /** Bumped at every main-frame start: a proof answer for an older document is thrown away. */
    var docGen = 0
        private set

    /** The page's Stop bridge is installed (only for a proven document). */
    var bridged = false
        private set
    /** The document now in the web view is the one loaded after a proof (FIX4 M1). */
    var proven = false
        private set
    var loads = 0
        private set
    var rebuilds = 0
        private set
    var holder: String? = null
        private set
    /** The proven page finished loading. */
    var loaded = false
        private set
    /** The owner's Stop, Pause or a lock unloaded it; only the owner's touch brings it back. */
    var blanked = false
        private set
    /** Unloaded for safety (a failed or lost proof, a load that never committed, a redirect): it reconnects by itself,
     *  with backoff, because nothing loads until serve.py proves itself again (FIX5 F1). */
    var unloaded = false
        private set
    /** Why it was last unloaded for safety (for the status line and the device checks). */
    var unloadedWhy: String? = null
        private set
    /** The last probe's answer, for his app's own "can't reach him" screen. */
    var lastProbe: Probe? = null
        private set
    var onState: (() -> Unit)? = null

    /** The web view (made on first use). Loading starts once serve.py proves itself. */
    fun webView(): WebView = view ?: make(wrapper).also { v ->
        FirstRun.clearOnce(appContext)
        view = v
        configure(v)
        startLoading()
    }

    /** Moves the page into [box] (a window of his), under [who] ("app", "session"). */
    fun attach(box: ViewGroup, who: String) {
        val v = webView()
        val parent = v.parent as? ViewGroup
        container = box
        holder = who
        if (parent === box) return
        parent?.removeView(v)
        wrapper.baseContext = box.context
        box.addView(v, ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
        v.onResume()
        v.resumeTimers()
        run(PageBridge.window(who))
    }

    /** Takes the page out of [box] if it is there; it keeps running under the service. */
    fun detach(box: ViewGroup) {
        val v = view ?: return
        if (v.parent === box) {
            box.removeView(v)
            wrapper.baseContext = appContext
            v.resumeTimers()
            container = null
            holder = null
            run(PageBridge.window("none"))
            // No window and no service: nothing may keep him running (review FIX3 N5).
            if (!Taylor.serviceUp && Taylor.page === this) Taylor.dropPage()
        }
    }

    fun pauseTimers() { view?.pauseTimers() }

    /** Calls into the page only while it is the proven document (FIX4 S2). */
    fun run(js: String) { if (proven) view?.evaluateJavascript(js, null) }

    /** Sends queued facts one at a time, each after a fresh proof; each leaves the queue only on the hook's 'ok'. */
    fun flushFacts() {
        if (view == null || !loaded || blanked || !proven || flushing) return
        if (Taylor.facts.peek() == null) return
        flushing = true
        val gen = docGen
        probe { found ->
            if (found != Probe.PROVEN) { flushing = false; unloadForSafety("fact re-proof"); return@probe }
            val v = view
            val item = Taylor.facts.peek()
            if (v == null || gen != docGen || !proven || item == null) { flushing = false; return@probe }
            v.evaluateJavascript(PageBridge.script(item.fn, item.text)) { r ->
                flushing = false
                if (r == PageBridge.OK && gen == docGen) { Taylor.facts.confirmed(item.text); flushFacts() }
            }
        }
    }

    /**
     * Review M1: Stop must quiet his page's mic and camera even when the page has no hook. The page is told (except
     * when the Stop came from the page itself), then asked whether every track it holds has ended; only an 'ok' to
     * that question keeps it loaded. No answer within [confirmMs] unloads it. A lock always unloads it, and so does
     * any Stop of a page that isn't the proven document.
     */
    fun stopMedia(source: String, confirmMs: Long = STOP_CONFIRM_MS) {
        val v = view ?: return
        main.removeCallbacksAndMessages(stopToken)
        if (source == "lock" || !loaded || !proven) { hardStop(); return }
        var ended = false
        when (source) {
            Taylor.SOURCE_PAGE -> {}                                          // the page stopped itself: not sent back
            Taylor.SOURCE_PAUSE -> run(PageBridge.paused(source))
            else -> run(PageBridge.stopped(source))
        }
        v.evaluateJavascript(PageBridge.MEDIA_ENDED) { r -> if (r == PageBridge.OK) ended = true }
        main.postAtTime({ if (!ended) hardStop() }, stopToken, SystemClock.uptimeMillis() + confirmMs)
    }

    /** The owner's unload (Stop, Pause, lock): every mic and camera track ends; only the owner brings it back. */
    fun hardStop() {
        val v = view ?: return
        main.removeCallbacksAndMessages(loadToken)
        main.removeCallbacksAndMessages(stopToken)
        unprove()
        probing = false
        retryPending = false
        blanked = true
        unloaded = false
        v.loadUrl(BLANK)
        DeviceChecks.note(appContext, "page.hardStop", "page unloaded")
        onState?.invoke()
    }

    /**
     * Unloaded for safety (FIX5 F1): the tracks end with the document, then the app keeps trying to prove serve.py
     * again (1 s, doubling, at most 30 s, for as long as the page exists). Nothing loads until PROVEN.
     */
    fun unloadForSafety(why: String) {
        val v = view ?: return
        // already unloaded with a retry pending (a redirect is seen twice): nothing more to do, the backoff stays
        if (unloaded && retryPending && !proven && !expectProvenStart) return
        main.removeCallbacksAndMessages(stopToken)
        unprove()
        probing = false
        if (blanked) return                              // the owner's unload wins: no retries
        unloaded = true
        unloadedWhy = why
        v.loadUrl(BLANK)
        DeviceChecks.note(appContext, "page.unloadedForSafety", why)
        onState?.invoke()
        retryLater()
    }

    /** "Try now" on his app's status line: prove serve.py at once and reset the backoff. */
    fun tryNow() {
        waitMs = FIRST_WAIT_MS
        main.removeCallbacksAndMessages(loadToken)
        retryPending = false
        startLoading()
    }

    /** A startLoading is scheduled. */
    private var retryPending = false

    private fun retryLater() {
        main.removeCallbacksAndMessages(loadToken)
        retryPending = true
        main.postAtTime({ retryPending = false; startLoading() }, loadToken, SystemClock.uptimeMillis() + waitMs)
        waitMs = (waitMs * 2).coerceAtMost(MAX_WAIT_MS)
    }

    /** The owner's touch: a pending Stop check is cancelled, and a blanked page loads again. */
    fun reloadIfBlanked() {
        main.removeCallbacksAndMessages(stopToken)
        if (!blanked && !unloaded) return
        blanked = false
        waitMs = FIRST_WAIT_MS
        startLoading()
    }

    /** Waits for his serve.py to prove itself, then loads his page. Nothing loads unproven. */
    fun startLoading() {
        // one load at a time: not while a probe is out or the app's own proven load is on its way
        if (probing || blanked || view == null || expectProvenStart) return
        main.removeCallbacksAndMessages(loadToken)
        retryPending = false
        // While stopped, nothing loads by itself; the owner's touch brings it back (review FIX2 6).
        if (Taylor.stopped) { blanked = true; onState?.invoke(); return }
        probing = true
        probe { found ->
            probing = false
            lastProbe = found
            onState?.invoke()
            val v = view ?: return@probe
            if (blanked) return@probe
            if (Taylor.stopped) { blanked = true; return@probe }
            if (found == Probe.PROVEN) {
                unprove()
                dead.set(false)                          // a new proof: the old link's death no longer counts
                bridged = StopBridge.install(v)
                expectProvenStart = true
                armedOrProven.set(true)
                allowNextMainFrame.set(true)
                // a proven load that never commits (a 204, a download, a dropped load) is retried (FIX5 F2)
                main.postAtTime({ if (expectProvenStart) unloadForSafety("load never committed") },
                    commitToken, SystemClock.uptimeMillis() + COMMIT_TIMEOUT_MS)
                val header = linkHeader()
                if (header != null) v.loadUrl(url, mapOf(LINK_HEADER to header)) else v.loadUrl(url)
                loads++
            } else {
                retryLater()
            }
        }
    }

    /** Every main-frame start: only the app's own proven load is proven; anything else is not (FIX4 M1). */
    internal fun pageStarted(startedUrl: String?) {
        docGen++
        if (expectProvenStart && startedUrl != null && startedUrl.startsWith(url)) {
            expectProvenStart = false
            main.removeCallbacksAndMessages(commitToken)
            proven = true
            unloaded = false
            unloadedWhy = null
            waitMs = FIRST_WAIT_MS
            startWatch()
            onState?.invoke()
            return
        }
        unprove()
        if (startedUrl == null || startedUrl == BLANK) return
        // a navigation the app didn't start: stop it, and prove serve.py again before anything loads
        view?.stopLoading()
        unexpectedNavigation()
    }

    internal fun pageFinished(finishedUrl: String?) {
        if (proven && finishedUrl != null && finishedUrl.startsWith(url)) { loaded = true; flushFacts() }
    }

    internal fun mainFrameError() {
        unprove()
        if (!blanked && !Taylor.stopped) retryLater()
    }

    /** A main-frame navigation the app didn't start (the page's own reload, a link): re-probe and load afresh. */
    internal fun unexpectedNavigation() {
        unprove()
        if (!blanked && !Taylor.stopped) startLoading()
    }

    /**
     * Runs off the main thread (WebViewClient.shouldInterceptRequest), for every request (FIX5 F3):
     * - a main-frame request passes only if the app itself just started it after a proof; a redirect of it is a
     *   failure, never followed (FIX5 N2); any other gets an empty 403 before a byte loads;
     * - a subresource passes only while a proven load is armed or its document is proven, and never once the
     *   keep-alive link has died, even before the main thread has heard.
     */
    internal fun intercept(requestUrl: Uri?, mainFrame: Boolean, redirect: Boolean): WebResourceResponse? {
        if (!mainFrame) return if (dead.get() || !armedOrProven.get() || !isOwnPage(requestUrl)) empty403() else null
        if (!isOwnPage(requestUrl)) return empty403()
        if (redirect) { main.post { unloadForSafety("redirect") }; return empty403() }
        if (!dead.get() && allowNextMainFrame.getAndSet(false)) return null
        main.post { unexpectedNavigation() }
        return empty403()
    }

    internal fun interceptMainFrame(requestUrl: Uri?): WebResourceResponse? = intercept(requestUrl, true, false)

    /** A proven media request is re-proven first; the request waits for the answer (FIX4 M1). */
    internal fun permissionRequested(request: PermissionRequest) {
        if (!proven) { request.deny(); return }
        val gen = docGen
        probe { found ->
            if (found != Probe.PROVEN) { request.deny(); unloadForSafety("grant re-proof"); return@probe }
            if (gen != docGen || !proven) { request.deny(); return@probe }
            val res = request.resources.toSet()
            val ask = MediaGate.Ask(PermissionRequest.RESOURCE_AUDIO_CAPTURE in res, PermissionRequest.RESOURCE_VIDEO_CAPTURE in res)
            val ok = MediaGate.allowed(ask, isOwnPage(request.origin), Taylor.stopped, true, Taylor.host.paired,
                Taylor.gate.current(), Taylor.mediaOkThisProcess)
            val grant = listOfNotNull(
                PermissionRequest.RESOURCE_AUDIO_CAPTURE.takeIf { ok.audio },
                PermissionRequest.RESOURCE_VIDEO_CAPTURE.takeIf { ok.video })
            if (grant.isNotEmpty()) request.grant(grant.toTypedArray()) else request.deny()
        }
    }

    /** While a proven page is up: the keep-alive link, and a fresh proof every [REPROVE_MS]. */
    private fun startWatch() {
        stopWatch()
        val gen = docGen
        link = runCatching {
            keepAlive {
                dead.set(true)                           // at once, on the link's thread: every request is refused now
                main.post { if (gen == docGen) unloadForSafety("keep-alive lost") }
            }
        }.getOrNull()
        if (link == null) { unloadForSafety("keep-alive failed to open"); return }
        scheduleReprove(gen)
    }

    private fun scheduleReprove(gen: Int) {
        main.postAtTime({
            if (proven && gen == docGen) probe { found ->
                if (proven && gen == docGen) { if (found != Probe.PROVEN) unloadForSafety("10 s re-proof") else scheduleReprove(gen) }
            }
        }, watchToken, SystemClock.uptimeMillis() + REPROVE_MS)
    }

    private fun stopWatch() {
        main.removeCallbacksAndMessages(watchToken)
        runCatching { link?.close() }
        link = null
    }

    /** The document stops counting as proven: no bridge, no watch, no facts, no media. */
    private fun unprove() {
        proven = false
        loaded = false
        expectProvenStart = false
        armedOrProven.set(false)
        allowNextMainFrame.set(false)
        main.removeCallbacksAndMessages(commitToken)
        stopWatch()
        view?.let { StopBridge.remove(it) }
        bridged = false
    }

    /** Review S12: a dead renderer must not take his service, hands and Stop tile with it. */
    fun rendererGone(): Boolean {
        val box = container
        val who = holder
        unprove()
        view?.let { (it.parent as? ViewGroup)?.removeView(it); runCatching { it.destroy() } }
        view = null
        probing = false
        rebuilds++
        DeviceChecks.note(appContext, "page.rendererGone", "rebuilt (${rebuilds})")
        if (box != null && who != null) attach(box, who) else webView()
        return true
    }

    fun destroy() {
        main.removeCallbacksAndMessages(loadToken)
        main.removeCallbacksAndMessages(commitToken)
        main.removeCallbacksAndMessages(stopToken)
        unprove()
        view?.let { (it.parent as? ViewGroup)?.removeView(it); it.destroy() }
        view = null
        container = null
        holder = null
    }

    /**
     * The page's own Stop reaches the app here (review S19, FIX2 5): a web message listener named TaylorAndroid,
     * offered only to his own origin, installed only for a proven document, acted on only from the top frame, and
     * only for the exact message "stop". The page calls `TaylorAndroid.postMessage('stop')`.
     */
    object StopBridge {
        const val NAME = "TaylorAndroid"
        const val MESSAGE = "stop"
        val ORIGINS = setOf("http://127.0.0.1:8765")

        fun accept(message: String?, origin: Uri?, isMainFrame: Boolean): Boolean =
            isMainFrame && message == MESSAGE && isOwnPage(origin)

        fun onMessage(message: String?, origin: Uri?, isMainFrame: Boolean) {
            if (accept(message, origin, isMainFrame)) Handler(Looper.getMainLooper()).post { Taylor.stop(Taylor.SOURCE_PAGE) }
        }

        /** False on a WebView without web message listeners: then the page has no bridge (its Stop still reaches
         *  serve.py, which pushes it to the app over the host channel). */
        fun install(v: WebView): Boolean = runCatching {
            if (!WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) return@runCatching false
            WebViewCompat.removeWebMessageListener(v, NAME)
            WebViewCompat.addWebMessageListener(v, NAME, ORIGINS) { _, msg, origin, isMainFrame, _ ->
                onMessage(msg.data, origin, isMainFrame)
            }
            true
        }.getOrDefault(false)

        fun remove(v: WebView) {
            runCatching {
                if (WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER))
                    WebViewCompat.removeWebMessageListener(v, NAME)
            }
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun configure(v: WebView) {
        SwBlock.installOnce()
        v.settings.javaScriptEnabled = true
        v.settings.domStorageEnabled = true
        v.settings.mediaPlaybackRequiresUserGesture = false
        v.settings.allowFileAccess = false
        v.settings.allowContentAccess = false
        // P2-SECRET 1: Android's autofill service is never asked to save what the owner types in his page (the
        // whisper and Settings fields), and never offers anything into it
        v.importantForAutofill = View.IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS
        v.webViewClient = object : WebViewClient() {
            // A page-initiated main-frame navigation never goes through: the app proves serve.py and loads afresh.
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                if (request.isForMainFrame) {
                    if (request.isRedirect) unloadForSafety("redirect") else if (isOwnPage(request.url)) unexpectedNavigation()
                    return true
                }
                return !isOwnPage(request.url)
            }
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? =
                intercept(request.url, request.isForMainFrame, request.isRedirect)
            override fun onPageStarted(view: WebView, u: String?, favicon: Bitmap?) = pageStarted(u)
            override fun onPageFinished(view: WebView, u: String?) = pageFinished(u)
            override fun onReceivedError(view: WebView, request: WebResourceRequest, error: WebResourceError) {
                if (request.isForMainFrame && isOwnPage(request.url)) mainFrameError()
            }
            override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail) = rendererGone()
        }
        v.webChromeClient = object : WebChromeClient() {
            override fun onPermissionRequest(request: PermissionRequest) = permissionRequested(request)
            // P2-SECRET 2 (review safety-13): nothing the page prints reaches logcat
            override fun onConsoleMessage(consoleMessage: ConsoleMessage?): Boolean = true
            override fun onShowFileChooser(w: WebView, cb: ValueCallback<Array<Uri>>, p: FileChooserParams): Boolean {
                val chooser = fileChooser
                if (chooser == null || !proven || !chooser(cb, p.createIntent())) cb.onReceiveValue(null)
                return true
            }
        }
    }

    companion object {
        const val PAGE_URL = "http://127.0.0.1:8765/"
        const val ALIVE_URL = "http://127.0.0.1:8765/api/native/alive"
        const val BLANK = "about:blank"
        /** The proven load's proof for serve.py's reserved slots (request 8, FIX7 3'). */
        const val LINK_HEADER = "X-Taylor-Link"
        const val STOP_CONFIRM_MS = 200L
        const val FIRST_WAIT_MS = 1_000L
        const val MAX_WAIT_MS = 30_000L
        const val REPROVE_MS = 10_000L
        /** A proven load that hasn't started its document in this long is retried (FIX5 F2). */
        const val COMMIT_TIMEOUT_MS = 15_000L
        /** No byte from the keep-alive link for this long counts as a dead serve.py. */
        const val ALIVE_SILENCE_MS = 1_500
        /** serve.py binds 127.0.0.1 only; "localhost" may resolve to [::1], where any app can listen (FIX4 S1). */
        private val OWN_HOSTS = setOf("127.0.0.1")

        /**
         * Set by his app's activity while it shows (review S14: "Restore papers" and other file inputs). Returns
         * false when it can't open a picker; the page's request is then cancelled.
         */
        @Volatile var fileChooser: ((ValueCallback<Array<Uri>>, Intent) -> Boolean)? = null

        fun isOwnPage(uri: Uri?): Boolean =
            uri != null && uri.scheme == "http" && uri.host in OWN_HOSTS && uri.port == 8765

        fun empty403() = WebResourceResponse("text/plain", "utf-8", 403, "Forbidden", emptyMap(), ByteArrayInputStream(ByteArray(0)))

        private fun probeLink(done: (Probe) -> Unit) {
            val main = Handler(Looper.getMainLooper())
            Thread {
                val found = runCatching { Taylor.link().probe() }.getOrDefault(Probe.DOWN)
                main.post { done(found) }
            }.start()
        }

        /**
         * The keep-alive link (request app__serve.py.md 8): GET /api/native/alive?c=…&m=HMAC(K, "app|alive|c") stays
         * open and serve.py writes a byte at least every 500 ms (an unauthenticated request gets 403 at once). End of stream, an error, or [ALIVE_SILENCE_MS] without a byte calls [onDead].
         */
        private fun keepAliveLink(onDead: () -> Unit): AutoCloseable {
            val closed = AtomicBoolean(false)
            var conn: HttpURLConnection? = null
            val query = runCatching { Taylor.link().aliveQuery() }.getOrNull()
            Thread {
                try {
                    if (query == null) throw IllegalStateException("not paired")
                    val c = URL("$ALIVE_URL?$query").openConnection() as HttpURLConnection
                    conn = c
                    c.connectTimeout = ALIVE_SILENCE_MS; c.readTimeout = ALIVE_SILENCE_MS
                    c.inputStream.use { s -> while (!closed.get() && s.read() >= 0) { /* a heartbeat */ } }
                } catch (_: Exception) { }
                if (!closed.get()) onDead()
            }.start()
            return AutoCloseable { closed.set(true); runCatching { conn?.disconnect() } }
        }
    }
}
