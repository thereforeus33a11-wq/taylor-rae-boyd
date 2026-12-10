package app.taylor.hands

import android.accessibilityservice.AccessibilityService
import android.view.accessibility.AccessibilityEvent
import app.taylor.Taylor
import app.taylor.assist.Facts
import app.taylor.check.DeviceChecks
import app.taylor.gate.GateInputs

/**
 * "Taylor's hands". In this build it only holds itself idle: his own package, no events, every read and gesture
 * path shut in [HandsGate], no cover, his keyboard switched back. Driving waits for hands slice 1's motor and
 * session loop.
 */
class HandsService : AccessibilityService(), Taylor.Stoppable {

    /** The package he drives in a session; null until slice 1's session loop sets it. */
    @Volatile private var driving: String? = null
    private val cover = CoverOverlay(this)
    private val keyboard = KeyboardSwitch(this)
    private val onGate: (GateInputs) -> Unit = { apply() }

    override fun onServiceConnected() {
        super.onServiceConnected()
        Taylor.register(this)
        Taylor.gate.listen(onGate)
        goIdle()
        DeviceChecks.note(this, "hands.connected", "yes")
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        // Idle: nothing is read. Slice 1's look builder reads through HandsGate.mayRead only.
        if (event == null) return
        if (!HandsGate.live(Taylor.gate.current(), System.currentTimeMillis(), Taylor.stopped)) goIdle()
    }

    override fun onInterrupt() {}

    override fun stopNow(source: String) {
        driving = null
        goIdle()
    }

    private fun apply() {
        val spec = HandsGate.filter(Taylor.gate.current(), System.currentTimeMillis(), Taylor.stopped, driving)
        if (spec.isIdle) goIdle() else ServiceInfoApplier.apply(this, spec)
    }

    fun goIdle() {
        ServiceInfoApplier.apply(this, FilterSpec.IDLE)
        cover.remove()
        keyboard.switchBack()
    }

    /** Device check 7 only, from his own setup screen: a pass-through cover for a few seconds. */
    fun coverTest(ms: Long) = cover.test(ms)
    /** Device check 7 only: his keyboard in for a few seconds, then back. */
    fun keyboardTest(ms: Long) = keyboard.test(ms)
    /** Device check 7 only: a picture of his own setup window, reported as size only and dropped. */
    fun windowPictureTest(onResult: (String) -> Unit) = WindowPictureTest.run(this, onResult)

    override fun onUnbind(intent: android.content.Intent?): Boolean {
        Taylor.unregister(this)
        Taylor.fact(Facts.HANDS_GONE)
        instance = null
        return super.onUnbind(intent)
    }

    override fun onCreate() { super.onCreate(); instance = this }
    override fun onDestroy() { instance = null; Taylor.unregister(this); super.onDestroy() }

    companion object {
        @Volatile var instance: HandsService? = null
            private set
    }
}
