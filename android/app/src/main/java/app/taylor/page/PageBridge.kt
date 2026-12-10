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
    fun window(which: String) = script("window", which)

    val NAMES = setOf("fact", "ownerSays", "stopped", "calledUp", "window")
}
