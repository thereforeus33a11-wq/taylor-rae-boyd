package app.taylor.page

import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import androidx.webkit.ServiceWorkerClientCompat
import androidx.webkit.ServiceWorkerControllerCompat
import androidx.webkit.WebViewFeature

/**
 * Review FIX4 M2: no Service Worker ever serves his page. His page registers none; anything that tries gets no
 * network (setBlockNetworkLoads) and an empty 403 for every request it would intercept, so a worker can't answer a
 * proven load in serve.py's place.
 */
object SwBlock {
    /** What the block needs from Android, so it can be checked without a real WebView. */
    interface Target {
        fun blockNetworkLoads(block: Boolean)
        fun noFiles()
        fun client(answer: (WebResourceRequest) -> WebResourceResponse)
    }

    /** The answer to every Service Worker request: an empty 403. */
    fun answer(@Suppress("UNUSED_PARAMETER") request: WebResourceRequest?): WebResourceResponse = PageHost.empty403()

    fun apply(t: Target) {
        t.blockNetworkLoads(true)
        t.noFiles()
        t.client(::answer)
    }

    @Volatile private var installed = false

    /** Installs the block on this process's WebView, once. False where the WebView has no Service Worker API. */
    fun installOnce(): Boolean {
        if (installed) return true
        installed = runCatching {
            if (!WebViewFeature.isFeatureSupported(WebViewFeature.SERVICE_WORKER_BASIC_USAGE)) return@runCatching false
            val c = ServiceWorkerControllerCompat.getInstance()
            apply(object : Target {
                override fun blockNetworkLoads(block: Boolean) {
                    if (WebViewFeature.isFeatureSupported(WebViewFeature.SERVICE_WORKER_BLOCK_NETWORK_LOADS))
                        c.serviceWorkerWebSettings.blockNetworkLoads = block
                }
                override fun noFiles() {
                    if (WebViewFeature.isFeatureSupported(WebViewFeature.SERVICE_WORKER_FILE_ACCESS))
                        c.serviceWorkerWebSettings.allowFileAccess = false
                    if (WebViewFeature.isFeatureSupported(WebViewFeature.SERVICE_WORKER_CONTENT_ACCESS))
                        c.serviceWorkerWebSettings.allowContentAccess = false
                }
                override fun client(answer: (WebResourceRequest) -> WebResourceResponse) {
                    if (WebViewFeature.isFeatureSupported(WebViewFeature.SERVICE_WORKER_SHOULD_INTERCEPT_REQUEST))
                        c.setServiceWorkerClient(object : ServiceWorkerClientCompat() {
                            override fun shouldInterceptRequest(request: WebResourceRequest) = answer(request)
                        })
                }
            })
            true
        }.getOrDefault(false)
        return installed
    }
}
