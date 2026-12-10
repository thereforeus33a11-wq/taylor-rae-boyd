package app.taylor.page

import android.annotation.SuppressLint
import android.content.Context
import android.content.MutableContextWrapper
import android.view.ViewGroup
import android.webkit.PermissionRequest
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.WebResourceRequest
import android.net.Uri

/**
 * Decision 14: his page lives in one web view that belongs to his foreground service. It is created once on a
 * MutableContextWrapper and moved into whichever of his windows is showing (his app's activity or the session
 * window). Moving never reloads it. With no window showing, its timers keep running.
 */
class PageHost(
    appContext: Context,
    private val url: String = PAGE_URL,
    private val make: (Context) -> WebView = { ctx -> WebView(ctx).also { configure(it) } },
) {
    private val wrapper = MutableContextWrapper(appContext)
    private var view: WebView? = null
    var loads = 0
        private set
    var holder: String? = null
        private set

    fun webView(): WebView = view ?: make(wrapper).also { v ->
        view = v
        v.loadUrl(url)
        loads++
    }

    /** Moves the page into [container] (a window of his), under [who] ("app", "session"). */
    fun attach(container: ViewGroup, who: String) {
        val v = webView()
        val parent = v.parent as? ViewGroup
        if (parent === container) { holder = who; return }
        parent?.removeView(v)
        wrapper.baseContext = container.context
        container.addView(v, ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
        v.onResume()
        v.resumeTimers()
        holder = who
        run(PageBridge.window(who))
    }

    /** Takes the page out of [container] if it is there; it keeps running under the service. */
    fun detach(container: ViewGroup) {
        val v = view ?: return
        if (v.parent === container) {
            container.removeView(v)
            wrapper.baseContext = wrapper.applicationContext
            v.resumeTimers()
            holder = null
            run(PageBridge.window("none"))
        }
    }

    fun run(js: String) { view?.evaluateJavascript(js, null) }

    fun destroy() {
        view?.let { (it.parent as? ViewGroup)?.removeView(it); it.destroy() }
        view = null
        holder = null
    }

    companion object {
        const val PAGE_URL = "http://127.0.0.1:8765/"
        private val OWN_HOSTS = setOf("127.0.0.1", "localhost")

        fun isOwnPage(uri: Uri?): Boolean =
            uri != null && uri.scheme == "http" && uri.host in OWN_HOSTS && uri.port == 8765

        @SuppressLint("SetJavaScriptEnabled")
        fun configure(v: WebView) {
            v.settings.javaScriptEnabled = true
            v.settings.domStorageEnabled = true
            v.settings.mediaPlaybackRequiresUserGesture = false
            v.settings.allowFileAccess = false
            v.settings.allowContentAccess = false
            v.webViewClient = object : WebViewClient() {
                // His page only: anything else opens outside the app (his browser is the other app).
                override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest) =
                    !isOwnPage(request.url)
            }
            v.webChromeClient = object : WebChromeClient() {
                override fun onPermissionRequest(request: PermissionRequest) {
                    val ok = isOwnPage(request.origin)
                    val allowed = request.resources.filter {
                        it == PermissionRequest.RESOURCE_AUDIO_CAPTURE || it == PermissionRequest.RESOURCE_VIDEO_CAPTURE
                    }
                    if (ok && allowed.isNotEmpty()) request.grant(allowed.toTypedArray()) else request.deny()
                }
            }
        }
    }
}
