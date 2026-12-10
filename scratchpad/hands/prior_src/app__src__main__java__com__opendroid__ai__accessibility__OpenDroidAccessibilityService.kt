
// @@ -3,6 +3,7 @@ package com.opendroid.ai.accessibility
import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.animation.ValueAnimator
import android.annotation.SuppressLint
import android.app.KeyguardManager
import android.content.BroadcastReceiver
import android.content.Context

// @@ -25,6 +26,8 @@ import com.opendroid.ai.R
import com.opendroid.ai.core.agent.AgentLoop
import com.opendroid.ai.core.agent.AgentState
import com.opendroid.ai.core.service.OpenDroidService
import com.opendroid.ai.core.voice.ListenFor
import com.opendroid.ai.core.voice.OpenMicrophones
import com.opendroid.ai.data.repository.SettingsRepository
import dagger.hilt.android.AndroidEntryPoint
import kotlinx.coroutines.CoroutineScope

// @@ -32,6 +35,7 @@ import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.launch
import javax.inject.Inject

// @@ -57,6 +61,10 @@ class OpenDroidAccessibilityService : AccessibilityService() {
    @Inject
    lateinit var habitRoutineEngine: dagger.Lazy<com.opendroid.ai.core.routine.HabitRoutineEngine>

    /** His screen, lent to her: told what happens on the screen, and the bar that shows while it is lent. */
    @Inject
    lateinit var hisScreen: com.opendroid.ai.core.life.phone.HisScreen

    private val serviceScope = CoroutineScope(Dispatchers.Main + SupervisorJob())
    private var windowManager: WindowManager? = null
    private var floatingView: FloatingWidgetView? = null

// @@ -77,11 +85,23 @@ class OpenDroidAccessibilityService : AccessibilityService() {
                Intent.ACTION_SCREEN_OFF -> {
                    isDeviceLocked = true
                    refreshFloatingButtonVisibility()
                    hisScreen.onScreenOff(System.currentTimeMillis())
                }
                Intent.ACTION_USER_PRESENT -> {
                    // ACTION_USER_PRESENT is broadcast when the user unlocks the device
                    isDeviceLocked = false
                    hisScreen.onUnlocked(System.currentTimeMillis())
                    refreshFloatingButtonVisibility()
                    // After a long quiet, her next moment of her own may come sooner. It never fails here.
                    serviceScope.launch {
                        try {
                            agentLoop.personaPhoneUnlocked()
                        } catch (e: kotlinx.coroutines.CancellationException) {
                            throw e
                        } catch (e: Exception) {
                            android.util.Log.w("OpenDroidA11y", "Unlock not passed on: ${e.javaClass.simpleName}")
                        }
                    }
                }
                Intent.ACTION_SCREEN_ON -> {
                    // Screen turned on but may still be locked; check KeyguardManager

// @@ -96,6 +116,8 @@ class OpenDroidAccessibilityService : AccessibilityService() {
    override fun onServiceConnected() {
        super.onServiceConnected()
        instance = this
        // An outing on his screen broken off by a stopped app left his sound at nothing: it is put back.
        hisScreen.restoreLeftovers()

        // Initialize lock state
        val keyguardManager = getSystemService(Context.KEYGUARD_SERVICE) as? KeyguardManager

// @@ -119,22 +141,99 @@ class OpenDroidAccessibilityService : AccessibilityService() {
        }

        serviceScope.launch {
            // The button follows the loop's state, and shows listening while the
            // microphone is open for his answer to a waiting plan: the loop keeps the
            // proposal as its state through that listen.
            agentLoop.agentState
                .combine(OpenMicrophones.open) { state, open -> ListenFor.shownOnButton(state, open) }
                .collectLatest { shown ->
                    floatingView?.updateState(shown)
                }
        }
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        if (event == null) return
        // What happens on the screen: when he last touched the phone, and while it is lent to her, what ends it.
        hisScreen.onEvent(event.eventType, event.packageName?.toString().orEmpty(), System.currentTimeMillis())
        if (event.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) {
            val pkg = event.packageName?.toString()
            // While his screen is lent to her, or a plan she started is running, what opens is
            // hers: no habit of his is learned from it.
            if (!pkg.isNullOrBlank() && pkg != packageName && !hisScreen.lent && !agentLoop.herPlanInFlight()) {
                habitRoutineEngine.get().recordAppOpen(pkg)
            }
        }
    }

    // --- His screen, lent to her ---

    private var lendBar: View? = null
    private var lendWatcher: View? = null

    /**
     * The bar at the top of his screen while it is lent to her ([text]), and a one-pixel watcher
     * that feels every touch outside it: either calls [onTouch]. The bar takes no touch itself, so
     * her taps reach the app under it.
     */
    fun showLendBar(text: String, onTouch: () -> Unit) {
        hideLendBar()
        val manager = windowManager ?: (getSystemService(Context.WINDOW_SERVICE) as WindowManager).also { windowManager = it }
        val bar = android.widget.TextView(this).apply {
            this.text = text
            setTextColor(android.graphics.Color.WHITE)
            textSize = 11f
            setBackgroundColor("#CC121216".toColorInt())
            setPadding(dpToPx(12), dpToPx(3), dpToPx(12), dpToPx(3))
        }
        val barParams = WindowManager.LayoutParams(
            WindowManager.LayoutParams.MATCH_PARENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or
                WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
            PixelFormat.TRANSLUCENT
        ).apply { gravity = Gravity.TOP or Gravity.START }
        val watcher = View(this)
        @Suppress("ClickableViewAccessibility")
        watcher.setOnTouchListener { _, motion ->
            if (motion.actionMasked == MotionEvent.ACTION_OUTSIDE || motion.actionMasked == MotionEvent.ACTION_DOWN) onTouch()
            false
        }
        val watcherParams = WindowManager.LayoutParams(
            1, 1,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL or
                WindowManager.LayoutParams.FLAG_WATCH_OUTSIDE_TOUCH,
            PixelFormat.TRANSPARENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = 0
            y = 0
        }
        try {
            manager.addView(bar, barParams)
            lendBar = bar
            manager.addView(watcher, watcherParams)
            lendWatcher = watcher
        } catch (e: Exception) {
            android.util.Log.w("OpenDroidA11y", "The bar on his screen did not show: ${e.javaClass.simpleName}")
        }
    }

    /** Takes the bar and the watcher off his screen. */
    fun hideLendBar() {
        for (view in listOfNotNull(lendBar, lendWatcher)) {
            try {
                windowManager?.removeView(view)
            } catch (e: Exception) {
                // Already gone.
            }
        }
        lendBar = null
        lendWatcher = null
    }

    override fun onInterrupt() {
        // Handle interruption
    }

// @@ -148,6 +247,7 @@ class OpenDroidAccessibilityService : AccessibilityService() {
        }
        serviceScope.cancel()
        removeFloatingButton()
        hideLendBar()
        instance = null
    }


// @@ -172,7 +272,7 @@ class OpenDroidAccessibilityService : AccessibilityService() {
        }

        val view = FloatingWidgetView(this)
        view.updateState(ListenFor.shownOnButton(agentLoop.agentState.value, OpenMicrophones.open.value))
        floatingView = view

        // Draw layer: renders the icon, including its animated glow, which can reach the

// @@ -599,17 +699,34 @@ class OpenDroidAccessibilityService : AccessibilityService() {

    // --- Screen Text Extraction ---

    /** True when the window in front is this app's own; see [isOwnWindowInFront]. */
    fun isOwnWindowInFront(): Boolean {
        val rootNode = rootInActiveWindow ?: return false
        val own = isOwnWindowInFront(rootNode.packageName, packageName)
        rootNode.recycle()
        return own
    }

    /**
     * The text on screen, or nothing while this app's own window is in front: its chat
     * and her notebook are never handed back as "what is on the screen". Callers that
     * report to the user ask [isOwnWindowInFront] first and say so.
     */
    fun getScreenText(): String {
        val rootNode = rootInActiveWindow ?: return ""
        val text = if (isOwnWindowInFront(rootNode.packageName, packageName)) "" else nodeTraversal.screenText(rootNode)
        rootNode.recycle()
        return text
    }

    /** A picture of the screen, or null when there is none to give, which includes this app's own window being in front. */
    suspend fun takeScreenshotAndEncode(): String? {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.R) {
            return null
        }
        if (isOwnWindowInFront()) {
            return null
        }
        return suspendCoroutine { continuation ->
            try {
                takeScreenshot(

// @@ -617,8 +734,9 @@ class OpenDroidAccessibilityService : AccessibilityService() {
                    mainExecutor,
                    object : TakeScreenshotCallback {
                        override fun onSuccess(screenshotResult: ScreenshotResult) {
                            // The buffer is let go on every path, the failed ones too.
                            val hardwareBuffer = screenshotResult.hardwareBuffer
                            try {
                                val colorSpace = screenshotResult.colorSpace
                                val bitmap = Bitmap.wrapHardwareBuffer(hardwareBuffer, colorSpace)
                                if (bitmap == null) {

// @@ -643,6 +761,8 @@ class OpenDroidAccessibilityService : AccessibilityService() {
                            } catch (e: Exception) {
                                e.printStackTrace()
                                continuation.resume(null)
                            } finally {
                                hardwareBuffer.close()
                            }
                        }


// @@ -659,9 +779,23 @@ class OpenDroidAccessibilityService : AccessibilityService() {
    }

    companion object {
        // The connected service itself, which owns its views (the floating button, the lend
        // bar and its watcher) and removes them when it goes. onDestroy clears this place, so
        // nothing holds the service or its views once the system has let it go.
        @SuppressLint("StaticFieldLeak")
        @Volatile
        private var instance: OpenDroidAccessibilityService? = null

        fun getInstance(): OpenDroidAccessibilityService? = instance

        /**
         * Puts [service] where the connected service stands, or clears the place. For
         * tests only: the system connects the real one, which a unit test cannot do, and
         * without one nothing that reads the screen through this service can be run.
         */
        @androidx.annotation.VisibleForTesting
        internal fun setInstanceForTest(service: OpenDroidAccessibilityService?) {
            instance = service
        }
    }
}
