package app.taylor.assist

import android.app.assist.AssistStructure
import android.text.InputType

/**
 * The words of the screen he was called over, flattened for serve.py (which runs KidGuard on them first).
 * Password and one-time-code fields are never read (P2-SECRET 3): by their input type when the app sets one, and by
 * their HTML (an `input` with type=password or a password / one-time-code autocomplete) for a web page, where the
 * input type may not be filled in.
 */
object AssistText {
    const val MAX = 8000

    fun flatten(s: AssistStructure): String {
        val out = StringBuilder()
        for (i in 0 until s.windowNodeCount) walk(s.getWindowNodeAt(i).rootViewNode, out)
        return out.toString().take(MAX)
    }

    private fun walk(n: AssistStructure.ViewNode?, out: StringBuilder) {
        if (n == null || out.length >= MAX) return
        if (isSecret(n.inputType, n.htmlInfo?.tag, n.htmlInfo?.attributes?.map { it.first to it.second })) return
        n.text?.toString()?.trim()?.takeIf { it.isNotEmpty() }?.let { out.append(it).append('\n') }
        for (i in 0 until n.childCount) walk(n.getChildAt(i), out)
    }

    /** A password or one-time-code field, by input type or by HTML. Pure, so the hands use it too. */
    fun isSecret(inputType: Int, htmlTag: String?, htmlAttrs: List<Pair<String?, String?>>?): Boolean {
        val cls = inputType and InputType.TYPE_MASK_CLASS
        val variation = inputType and InputType.TYPE_MASK_VARIATION
        if (cls == InputType.TYPE_CLASS_TEXT && variation in TEXT_SECRET) return true
        if (cls == InputType.TYPE_CLASS_NUMBER && variation == InputType.TYPE_NUMBER_VARIATION_PASSWORD) return true
        if (htmlTag != null && htmlTag.equals("input", ignoreCase = true) && htmlAttrs != null) {
            for ((k, v) in htmlAttrs) {
                val key = k?.lowercase() ?: continue
                val value = v?.lowercase()?.trim() ?: continue
                if (key == "type" && value == "password") return true
                if (key == "autocomplete" && value.split(' ').any { it in SECRET_AUTOCOMPLETE }) return true
            }
        }
        return false
    }

    private val TEXT_SECRET = setOf(
        InputType.TYPE_TEXT_VARIATION_PASSWORD,
        InputType.TYPE_TEXT_VARIATION_WEB_PASSWORD,
        InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD,
    )
    private val SECRET_AUTOCOMPLETE = setOf("one-time-code", "current-password", "new-password")
}
