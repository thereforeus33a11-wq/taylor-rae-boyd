package app.taylor.gate

/** His apps ticks (house.hands.apps): not his, look only, his account. */
enum class AppTick { NOT, LOOK, HIS;
    companion object {
        fun parse(v: Any?): AppTick = when (v) { "look" -> LOOK; "his" -> HIS; else -> NOT }
    }
}

/**
 * The owner's switches as serve.py hands them to this app (GET /api/native/gate, request file
 * _work/phase2/requests/app__serve.py.md). Every value is already the effective one (the Safety master applied,
 * quiet hours worked out on the phone's clock). Anything missing or unknown reads the safe way.
 */
data class GateInputs(
    val hands: Boolean = false,
    val realScreen: Boolean = false,
    val paused: Boolean = false,
    val ears: Boolean = false,
    val eyes: Boolean = false,
    val apps: Map<String, AppTick> = emptyMap(),
    val sight: String = "words",
    val phoneShow: Boolean = false,
    /** Safety item App allowlist (`apps`), effective value. Missing reads ON. */
    val appAllowlist: Boolean = true,
    /** Safety item Settings and home screen look-only (`settingsLook`), effective value. Missing reads ON. */
    val settingsLook: Boolean = true,
    val quiet: Boolean = false,
    val kidUntil: Long? = null,
    val updatedAt: Long = 0L,
) {
    fun tick(pkg: String?): AppTick = if (pkg == null) AppTick.NOT else apps[pkg] ?: AppTick.NOT
    fun kidStepped(nowMs: Long): Boolean = kidUntil != null && kidUntil > nowMs

    companion object {
        /** Not paired, nothing heard yet, or a shape this build doesn't know: everything of his hands off. */
        val SAFE = GateInputs()
    }
}
