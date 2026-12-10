package app.taylor.page

import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.content.MutableContextWrapper
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.view.ViewGroup
import android.webkit.PermissionRequest
import android.webkit.RenderProcessGoneDetail
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import app.taylor.Taylor
import app.taylor.check.DeviceChecks

/**
 * Decision 14: his page lives in one web view, made once on a MutableContextWrapper and moved into whichever of his
 * windows is showing (his app's activity or the session window). Moving never reloads it. With no window showing,
 * its timers keep running.
 *
 * It loads only once his serve.py proves itself (ServeLink, polled with backoff; or, unproven, only on the owner's
 * per-process choice, with no media, facts or Stop bridge), retries after a main-frame error, and
 * rebuilds itself if its renderer dies. A Stop quiets it through the page's hook, or blanks it (about:blank) when
 * the hook doesn't answer within [STOP_CONFIRM_MS], and always on a screen lock; it comes back only when the owner
 * opens his app or calls him up.
 */
class PageHost(
    private val appContext: Context,
    private val url: String = PAGE_URL,
    private val make: (Context) -> WebView = { ctx -> WebView(ctx) },
    /** Is his serve.py up, and did it prove itself (ServeLink)? Answers on the main thread. */
    private val probe: (done: (Probe) -> Unit) -> Unit = ::probeLink,
) {
    private val wrapper = MutableContextWrapper(appContext)
    private val main = Handler(Looper.getMainLooper())
    private var view: WebView? = null
    private var container: ViewGroup? = null
    private var waitMs = FIRST_WAIT_MS
    private var probing = false
    private val loadToken = Any()
    private val stopToken = Any()
    /** The page's Stop bridge is installed on this WebView (only while the loaded page is proven). */
    var bridged = false
        private set
    /** The page now loaded came from a serve.py that proved itself (review FIX3 N1). Media, facts and the Stop
     *  bridge need it. */
    var proven = false
        private set

    var loads = 0
        private set
    var rebuilds = 0
        private set
    var holder: String? = null
        private set
    /** The page answered (onPageFinished for his page). */
    var loaded = false
        private set
    /** A Stop blanked it; it comes back on the owner's next open or call-up. */
    var blanked = false
        private set

    /** The web view (made on first use). Loading starts once serve.py answers. */
    fun webView(): WebView = view ?: make(wrapper).also { v ->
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

    fun run(js: String) { view?.evaluateJavascript(js, null) }

    /** Sends queued facts one at a time; each leaves the queue only when the page's hook says 'ok'. */
    fun flushFacts() {
        val v = view ?: return
        if (!loaded || blanked || !proven) return
        val item = Taylor.facts.peek() ?: return
        v.evaluateJavascript(PageBridge.script(item.fn, item.text)) { r ->
            if (r == PageBridge.OK) { Taylor.facts.confirmed(item.text); flushFacts() }
        }
    }

    /**
     * Review M1: Stop must quiet his page's mic and camera even when the page has no hook. The page is told (except
     * when the Stop came from the page itself), then asked whether every track it holds has ended; only a 'ok' to
     * that question keeps it loaded. No answer within [confirmMs] unloads it. A lock always unloads it.
     */
    fun stopMedia(source: String, confirmMs: Long = STOP_CONFIRM_MS) {
        val v = view ?: return
        main.removeCallbacksAndMessages(stopToken)
        if (source == "lock" || !loaded) { hardStop(); return }
        var ended = false
        when (source) {
            Taylor.SOURCE_PAGE -> {}                                          // the page stopped itself: not sent back
            Taylor.SOURCE_PAUSE -> v.evaluateJavascript(PageBridge.paused(source), null)
            else -> v.evaluateJavascript(PageBridge.stopped(source), null)
        }
        v.evaluateJavascript(PageBridge.MEDIA_ENDED) { r -> if (r == PageBridge.OK) ended = true }
        main.postAtTime({ if (!ended) hardStop() }, stopToken, android.os.SystemClock.uptimeMillis() + confirmMs)
    }

    /** Unloads the page: every mic and camera track it held ends with it. */
    fun hardStop() {
        val v = view ?: return
        main.removeCallbacksAndMessages(loadToken)
        main.removeCallbacksAndMessages(stopToken)
        probing = false
        blanked = true
        loaded = false
        proven = false
        v.loadUrl(BLANK)
        DeviceChecks.note(appContext, "page.hardStop", "page unloaded")
    }

    /** The owner's touch: a pending Stop check is cancelled, and a blanked page loads again. */
    fun reloadIfBlanked() {
        main.removeCallbacksAndMessages(stopToken)
        if (!blanked) return
        blanked = false
        startLoading()
    }

    /** Waits for serve.py, then loads his page. */
    fun startLoading() {
        if (probing || blanked || view == null) return
        // While stopped, nothing loads by itself; the owner's touch brings it back (review FIX2 6).
        if (Taylor.stopped) { blanked = true; return }
        probing = true
        probe { found ->
            probing = false
            val v = view ?: return@probe
            if (blanked) return@probe
            if (Taylor.stopped) { blanked = true; return@probe }
            val unprovenView = found == Probe.UNPROVEN && Taylor.showUnprovenThisProcess
            if (found == Probe.PROVEN || unprovenView) {
                waitMs = FIRST_WAIT_MS
                proven = found == Probe.PROVEN
                if (proven) bridged = StopBridge.install(v) else { StopBridge.remove(v); bridged = false }
                v.loadUrl(url)
                loads++
            } else {
                main.postAtTime({ startLoading() }, loadToken, android.os.SystemClock.uptimeMillis() + waitMs)
                waitMs = (waitMs * 2).coerceAtMost(MAX_WAIT_MS)
            }
        }
    }

    internal fun pageFinished(finishedUrl: String?) {
        if (finishedUrl != null && finishedUrl.startsWith(url)) { loaded = true; flushFacts() }
    }

    internal fun mainFrameError() {
        loaded = false
        if (!blanked && !Taylor.stopped) main.postAtTime({ startLoading() }, loadToken, android.os.SystemClock.uptimeMillis() + waitMs)
    }

    /** Review S12: a dead renderer must not take his service, hands and Stop tile with it. */
    fun rendererGone(): Boolean {
        val box = container
        val who = holder
        view?.let { (it.parent as? ViewGroup)?.removeView(it); runCatching { it.destroy() } }
        view = null
        loaded = false
        proven = false
        bridged = false
        probing = false
        rebuilds++
        DeviceChecks.note(appContext, "page.rendererGone", "rebuilt (${rebuilds})")
        if (box != null && who != null) attach(box, who) else webView()
        return true
    }

    fun destroy() {
        main.removeCallbacksAndMessages(loadToken)
        main.removeCallbacksAndMessages(stopToken)
        view?.let { (it.parent as? ViewGroup)?.removeView(it); it.destroy() }
        view = null
        container = null
        holder = null
        loaded = false
    }

    /**
     * The page's own Stop reaches the app here (review S19, FIX2 5): a web message listener named TaylorAndroid,
     * offered only to his own origin and acted on only from the top frame, and only for the exact message "stop".
     * The page calls `TaylorAndroid.postMessage('stop')`.
     */
    object StopBridge {
        const val NAME = "TaylorAndroid"
        const val MESSAGE = "stop"
        val ORIGINS = setOf("http://127.0.0.1:8765", "http://localhost:8765")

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
        v.settings.javaScriptEnabled = true
        v.settings.domStorageEnabled = true
        v.settings.mediaPlaybackRequiresUserGesture = false
        v.settings.allowFileAccess = false
        v.settings.allowContentAccess = false
        v.webViewClient = object : WebViewClient() {
            // His page only: anything else opens outside the app (his browser is the other app).
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest) = !isOwnPage(request.url)
            override fun onPageFinished(view: WebView, u: String?) = pageFinished(u)
            override fun onReceivedError(view: WebView, request: WebResourceRequest, error: WebResourceError) {
                if (request.isForMainFrame && isOwnPage(request.url)) mainFrameError()
            }
            override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail) = rendererGone()
        }
        v.webChromeClient = object : WebChromeClient() {
            override fun onPermissionRequest(request: PermissionRequest) {
                val res = request.resources.toSet()
                val ask = MediaGate.Ask(PermissionRequest.RESOURCE_AUDIO_CAPTURE in res, PermissionRequest.RESOURCE_VIDEO_CAPTURE in res)
                val ok = MediaGate.allowed(ask, isOwnPage(request.origin), Taylor.stopped, proven, Taylor.host.paired,
                    Taylor.gate.current(), Taylor.mediaOkThisProcess)
                val grant = listOfNotNull(
                    PermissionRequest.RESOURCE_AUDIO_CAPTURE.takeIf { ok.audio },
                    PermissionRequest.RESOURCE_VIDEO_CAPTURE.takeIf { ok.video })
                if (grant.isNotEmpty()) request.grant(grant.toTypedArray()) else request.deny()
            }
            override fun onShowFileChooser(w: WebView, cb: ValueCallback<Array<Uri>>, p: FileChooserParams): Boolean {
                val chooser = fileChooser
                if (chooser == null || !chooser(cb, p.createIntent())) cb.onReceiveValue(null)
                return true
            }
        }
    }

    companion object {
        const val PAGE_URL = "http://127.0.0.1:8765/"
        const val BLANK = "about:blank"
        const val STOP_CONFIRM_MS = 200L
        const val FIRST_WAIT_MS = 1_000L
        const val MAX_WAIT_MS = 30_000L
        private val OWN_HOSTS = setOf("127.0.0.1", "localhost")

        /**
         * Set by his app's activity while it shows (review S14: "Restore papers" and other file inputs). Returns
         * false when it can't open a picker; the page's request is then cancelled.
         */
        @Volatile var fileChooser: ((ValueCallback<Array<Uri>>, Intent) -> Boolean)? = null

        fun isOwnPage(uri: Uri?): Boolean =
            uri != null && uri.scheme == "http" && uri.host in OWN_HOSTS && uri.port == 8765

        private fun probeLink(done: (Probe) -> Unit) {
            val main = Handler(Looper.getMainLooper())
            Thread {
                val found = runCatching { Taylor.link().probe() }.getOrDefault(Probe.DOWN)
                main.post { done(found) }
            }.start()
        }
    }
}
