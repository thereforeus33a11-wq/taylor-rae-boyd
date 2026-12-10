package app.taylor.page

import org.json.JSONObject

/**
 * Calls into his page (window.__taylor.native, request file app__js__main.js.md). Each script returns 'ok' when the
 * page's hook took the call and 'none' when the hook isn't there yet; evaluateJavascript hands that back as "\"ok\"".
 */
object PageBridge {
    const val OK = "\"ok\""

    fun script(fn: String, arg: String?): String {
        val a = if (arg == null) "" else JSONObject.quote(arg)
        return "(function(){var n=window.__taylor&&window.__taylor.native;" +
            "if(n&&typeof n.$fn==='function'){n.$fn($a);return 'ok';}return 'none';})();"
    }
    fun fact(text: String) = script("fact", text)
    fun calledUp(fact: String) = script("calledUp", fact)
    fun ownerSays(text: String) = script("ownerSays", text)
    fun stopped(source: String) = script("stopped", source)
    /** Pause, told apart from Stop (review FIX3 N2). */
    fun paused(source: String) = script("paused", source)
    fun window(which: String) = script("window", which)

    /**
     * A question, not an echo (review FIX2 5): 'ok' only when the page's `mediaEnded()` says every mic and camera
     * track it holds has ended. A missing hook, or any track still live, answers 'live'.
     */
    const val MEDIA_ENDED = "(function(){var n=window.__taylor&&window.__taylor.native;" +
        "if(n&&typeof n.mediaEnded==='function'&&n.mediaEnded()===true){return 'ok';}return 'live';})();"

    val NAMES = setOf("fact", "ownerSays", "stopped", "paused", "calledUp", "window", "mediaEnded")
}
