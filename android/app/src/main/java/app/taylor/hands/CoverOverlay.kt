package app.taylor.hands

import android.accessibilityservice.AccessibilityService
import android.graphics.PixelFormat
import android.os.Handler
import android.os.Looper
import android.view.View
import android.view.WindowManager

/** The cover over the driven window (TYPE_ACCESSIBILITY_OVERLAY). The owner's touches pass through it. */
class CoverOverlay(private val service: AccessibilityService) {
    private var view: View? = null
    private val main = Handler(Looper.getMainLooper())

    fun show() {
        if (view != null) return
        val wm = service.getSystemService(WindowManager::class.java) ?: return
        val v = View(service).apply { setBackgroundColor(0x2200B3B3) }
        val lp = WindowManager.LayoutParams(
            WindowManager.LayoutParams.MATCH_PARENT, WindowManager.LayoutParams.MATCH_PARENT,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
            PixelFormat.TRANSLUCENT)
        wm.addView(v, lp)
        view = v
    }

    fun remove() {
        val v = view ?: return
        runCatching { service.getSystemService(WindowManager::class.java)?.removeView(v) }
        view = null
    }

    fun test(ms: Long) { main.post { show() }; main.postDelayed({ remove() }, ms) }
}
