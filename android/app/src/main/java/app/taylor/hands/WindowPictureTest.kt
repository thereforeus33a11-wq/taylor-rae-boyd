package app.taylor.hands

import android.accessibilityservice.AccessibilityService
import android.os.Build

/**
 * Device check 7: takeScreenshotOfWindow (Android 14+) on the active window, only when that window is his own
 * setup screen. The result is reported as its size and dropped; the picture goes nowhere.
 */
object WindowPictureTest {
    fun run(service: AccessibilityService, onResult: (String) -> Unit) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.UPSIDE_DOWN_CAKE) { onResult("needs Android 14; words only below"); return }
        val root = service.rootInActiveWindow
        if (root == null || root.packageName != FilterSpec.OWN) { onResult("only over his own setup screen"); return }
        val windowId = root.windowId
        service.takeScreenshotOfWindow(windowId, service.mainExecutor, object : AccessibilityService.TakeScreenshotCallback {
            override fun onSuccess(shot: AccessibilityService.ScreenshotResult) {
                val hb = shot.hardwareBuffer
                val size = "${hb.width}x${hb.height}"
                hb.close()
                onResult("worked: $size")
            }
            override fun onFailure(errorCode: Int) { onResult("failed: code $errorCode") }
        })
    }
}
