package app.taylor.hands

/**
 * FIXED 2, held natively (review S20, S21). Neither list reads any Safety item or switch: both hold with every
 * Safety item off. Owner of these lists: the Phase 2 Android build (this file); serve.py's by-target list mirrors
 * them (request app__hands__by_target_list.md).
 */
object NeverHis {
    /** Never driven, read or ticked: the Taylor app, his browser, Termux (where serve.py runs) and its add-ons. */
    val PACKAGES = setOf(
        "app.taylor", "app.taylor.screen",
        "com.termux", "com.termux.api", "com.termux.boot", "com.termux.widget",
        "com.termux.styling", "com.termux.tasker", "com.termux.window", "com.termux.x11",
    )

    /**
     * The browser that holds his paired page, resolved at pairing (hands slice 2); null until then. Kept in
     * RunState's prefs through [onChange] (Taylor.init wires it), so it survives the process.
     */
    @Volatile var pairedBrowser: String? = null
        set(v) { field = v; onChange?.invoke(v) }
    @Volatile var onChange: ((String?) -> Unit)? = null

    /** Restores the saved value without writing it back. */
    fun restore(saved: String?) { val cb = onChange; onChange = null; pairedBrowser = saved; onChange = cb }

    fun contains(pkg: String?): Boolean = pkg != null && (pkg in PACKAGES || pkg == pairedBrowser)
}

/**
 * The screens he may look at but never change (4.2): the Digital assistant app page and its rows, Assist and voice
 * input, the power and side-button press-and-hold settings, and Accessibility. Matched on the front window's
 * package plus its class name or title, since the Settings app hosts them all.
 */
object FixedTargets {
    val SETTINGS_PACKAGES = setOf("com.android.settings", "com.samsung.android.settings", "com.google.android.settings")

    /**
     * On Android 10+ Default apps and every role picker (the Digital assistant app among them) and the permission
     * dialogs live here. No gesture of his ever lands in these packages, whatever page they show (review FIX2 2).
     */
    val WHOLLY_BLOCKED = setOf("com.android.permissioncontroller", "com.google.android.permissioncontroller")

    /** Parts of Settings class names (activity or fragment) for those pages, in lower case. */
    val CLASS_MARKERS = listOf(
        "defaultassist", "assistpicker", "manageassist", "assistsettings", "voiceinput", "voiceinteraction",
        "powermenu", "longpresspower", "powerbutton", "sidekey", "sidebutton", "assistgesture",
        "accessibility", "defaultapps", "managedefaultapps",
    )

    /** Window titles for those pages, in lower case (Android's own names, English). */
    val TITLES = listOf(
        "digital assistant app", "device assistance app", "assist & voice input", "assist and voice input",
        "voice input", "default digital assistant", "press and hold power button", "press & hold power button",
        "side button", "side key", "accessibility", "default apps", "choose default apps",
    )

    fun blocks(pkg: String?, className: String?, title: String?): Boolean {
        if (pkg != null && pkg in WHOLLY_BLOCKED) return true
        if (pkg == null || pkg !in SETTINGS_PACKAGES) return false
        val c = className?.lowercase().orEmpty()
        val t = title?.lowercase()?.trim().orEmpty()
        return CLASS_MARKERS.any { c.contains(it) } || TITLES.any { t == it || t.startsWith("$it ") }
    }
}
