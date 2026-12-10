package app.taylor.page

import org.json.JSONObject

/**
 * Calls into his page (window.__taylor.native, request file app__js__main.js.md). Every call is a no-op when the
 * page doesn't have the hook yet.
 */
object PageBridge {
    fun script(fn: String, arg: String?): String {
        val a = if (arg == null) "" else JSONObject.quote(arg)
        return "(function(){var n=window.__taylor&&window.__taylor.native;" +
            "if(n&&typeof n.$fn==='function'){n.$fn($a);}})();"
    }
    fun fact(text: String) = script("fact", text)
    fun ownerSays(text: String) = script("ownerSays", text)
    fun stopped(source: String) = script("stopped", source)
    fun calledUp(fact: String) = script("calledUp", fact)
    fun window(which: String) = script("window", which)

    val NAMES = setOf("fact", "ownerSays", "stopped", "calledUp", "window")
}
