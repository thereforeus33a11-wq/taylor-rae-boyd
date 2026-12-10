package app.taylor.assist

import android.app.Activity
import android.app.KeyguardManager
import android.os.Bundle
import app.taylor.Taylor
import app.taylor.check.DeviceChecks

/**
 * The second door: apps that send ACTION_ASSIST, and a headset's VOICE_COMMAND, land here. It shows the same session
 * view as the long press (no screen comes with these).
 */
class AssistActivity : Activity(), Taylor.Stoppable {
    private lateinit var view: SessionView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (getSystemService(KeyguardManager::class.java)?.isKeyguardLocked == true) {
            DeviceChecks.note(this, "check8.lockScreen", "assist door closed at once")
            Taylor.fact(Facts.LOCK_SCREEN)
            finish()
            return
        }
        view = SessionView(this, onOpen = { SessionView.openApp(this); finish() },
            onWake = { if (!Taylor.host.wake()) view.say("Pair his app first (Termux: python serve.py --pair-app).") })
        setContentView(view)
        DeviceChecks.note(this, "assistDoor", intent?.action ?: "?")
        Taylor.ownerCallUp()
        val g = Taylor.gate.current()
        view.face(if (g.paused) Face.PAUSED else Face.LIVE)
        Taylor.page?.run(app.taylor.page.PageBridge.calledUp(Facts.CALLED_UP))
    }

    override fun onStart() { super.onStart(); Taylor.register(this); if (::view.isInitialized) view.showPage(Taylor.page) }
    override fun onStop() { Taylor.unregister(this); if (::view.isInitialized) view.releasePage(Taylor.page); super.onStop() }
    override fun stopNow(source: String) { runOnUiThread { finish() } }
}
