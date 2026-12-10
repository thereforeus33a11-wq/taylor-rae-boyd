package app.taylor.page

import android.content.Context
import android.webkit.CookieManager
import android.webkit.WebStorage
import androidx.core.content.edit

/**
 * FIX5 N1: on the first run of this version only, before the first page load, the web view's storage is emptied
 * (DOM storage, IndexedDB, cache storage, Service Worker registrations, cookies), so nothing an earlier build or any
 * page left behind can answer a proven load. His data lives in serve.py's files, not in the web view.
 *
 * It also drops the page's own conveniences kept in localStorage (`taylor.settings`: the model pick, voice, engine,
 * framing and captions; `taylor.setAsideSeen`). On a first install there is nothing there, so nothing is lost.
 * `deleteAllData` runs asynchronously; on a fresh install there is nothing for the first load to race.
 */
object FirstRun {
    const val KEY = "webStorageCleared_v1"

    fun clearOnce(ctx: Context, clear: () -> Unit = ::clearWebViewStorage): Boolean {
        val p = ctx.getSharedPreferences("first_run", Context.MODE_PRIVATE)
        if (p.getBoolean(KEY, false)) return false
        runCatching(clear)
        p.edit(commit = true) { putBoolean(KEY, true) }
        return true
    }

    private fun clearWebViewStorage() {
        WebStorage.getInstance().deleteAllData()
        CookieManager.getInstance().removeAllCookies(null)
    }
}
