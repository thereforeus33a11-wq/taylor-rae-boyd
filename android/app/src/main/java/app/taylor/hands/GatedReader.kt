package app.taylor.hands

import android.accessibilityservice.AccessibilityService
import android.view.accessibility.AccessibilityNodeInfo
import app.taylor.Taylor

/**
 * The one place his hands read another app's window (review S11). Every read asks HandsGate first, then checks the
 * root really is the driven app's before handing it on. Slice 1's look builder reads through here only.
 */
object GatedReader {
    fun drivenRoot(service: AccessibilityService, driving: String?): AccessibilityNodeInfo? {
        val g = Taylor.gate.current()
        val now = System.currentTimeMillis()
        if (!HandsGate.mayRead(g, now, Taylor.stopped, driving, driving)) return null
        val root = service.rootInActiveWindow ?: return null
        return if (HandsGate.mayRead(g, now, Taylor.stopped, driving, root.packageName?.toString())) root else null
    }

    /**
     * The words of the driven app's window, for slice 1's look builder: through the gate, and never a password field
     * (P2-SECRET 4): a node Android marks isPassword is skipped with everything under it.
     */
    fun drivenText(service: AccessibilityService, driving: String?): String? {
        val root = drivenRoot(service, driving) ?: return null
        return textOf(root)
    }

    /** Pure over the node tree, so it can be tested on real AccessibilityNodeInfo objects. */
    fun textOf(root: AccessibilityNodeInfo, max: Int = 8000): String {
        val out = StringBuilder()
        fun walk(n: AccessibilityNodeInfo?) {
            if (n == null || out.length >= max || n.isPassword) return
            n.text?.toString()?.trim()?.takeIf { it.isNotEmpty() }?.let { out.append(it).append('\n') }
            for (i in 0 until n.childCount) walk(n.getChild(i))
        }
        walk(root)
        return out.toString().take(max)
    }

    /** Whether a picture of the driven window may be taken now (Android 14+ takeScreenshotOfWindow, slice 1). */
    fun mayPictureNow(driving: String?): Boolean =
        HandsGate.mayPicture(Taylor.gate.current(), System.currentTimeMillis(), Taylor.stopped, driving)
}
