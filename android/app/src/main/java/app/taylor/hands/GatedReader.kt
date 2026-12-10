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

    /** Whether a picture of the driven window may be taken now (Android 14+ takeScreenshotOfWindow, slice 1). */
    fun mayPictureNow(driving: String?): Boolean =
        HandsGate.mayPicture(Taylor.gate.current(), System.currentTimeMillis(), Taylor.stopped, driving)
}
