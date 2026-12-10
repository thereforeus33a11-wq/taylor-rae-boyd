package app.taylor.assist

import android.app.KeyguardManager
import android.app.assist.AssistStructure
import android.content.Context
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.os.Bundle
import android.service.voice.VoiceInteractionSession
import android.view.View
import app.taylor.Taylor
import app.taylor.check.DeviceChecks
import java.io.ByteArrayOutputStream

/**
 * The window that opens when the owner calls him up. It shows his live page (moved in from his service,
 * decision 13 and 14), or the placeholder bubble when his service isn't running. Assist text and the picture are
 * kept only as AssistGate says, sent only to serve.py, and never written down here.
 */
class TaylorSession(ctx: Context) : VoiceInteractionSession(ctx), Taylor.Stoppable {

    private lateinit var view: SessionView
    private var front: String? = null
    private var text: String? = null
    private var picture: Bitmap? = null
    private var textArrived = false
    private var pictureArrived = false
    private var locked = false

    override fun onCreateContentView(): View {
        view = SessionView(context, onOpen = { SessionView.openApp(context); hide() },
            onWake = { if (!Taylor.host.wake()) view.say("Pair his app first (Termux: python serve.py --pair-app).") })
        return view
    }

    override fun onShow(args: Bundle?, showFlags: Int) {
        super.onShow(args, showFlags)
        Taylor.register(this)
        locked = context.getSystemService(KeyguardManager::class.java)?.isKeyguardLocked == true
        if (locked) {
            DeviceChecks.note(context, "check8.lockScreen", "closed at once")
            Taylor.fact(Facts.LOCK_SCREEN)
            forget()
            hide()
            return
        }
        view.showPage(Taylor.page)
        if (args?.getBoolean(OWN_ARG) == true) return   // his own window: no call-up, no screen
        Taylor.ownerCallUp(this)
        // Android hands the text and the picture after onShow, in either order, or not at all.
        view.postDelayed(decideOnce, WAIT_MS)
    }

    override fun onHandleAssist(state: AssistState) {
        if (locked) return
        val s: AssistStructure? = state.assistStructure
        front = s?.activityComponent?.packageName ?: front
        textArrived = s != null
        DeviceChecks.note(context, "check3.text", if (textArrived) "arrived" else "not given")
        if (s != null) text = AssistText.flatten(s)
        gotText = true
        if (gotPicture) view.post(decideOnce)
    }

    override fun onHandleScreenshot(screenshot: Bitmap?) {
        if (locked) return
        pictureArrived = screenshot != null
        DeviceChecks.note(context, "check3.picture", if (pictureArrived) "arrived" else "not given")
        picture = screenshot
        gotPicture = true
        if (gotText) view.post(decideOnce)
    }

    private var gotText = false
    private var gotPicture = false
    private var decided = false
    private val decideOnce = Runnable { if (!decided) { decided = true; decide() } }

    private fun decide() {
        val home = front != null && front == homePackage()
        val d = AssistGate.decide(Taylor.gate.current(),
            CallUp(front, label(front), home, locked, textArrived, pictureArrived),
            System.currentTimeMillis(), Taylor.stopped)
        if (d.closeAtOnce) { forget(); hide(); return }
        view.face(d.face)
        var fact = d.fact
        if ((d.keepText || d.keepPicture) && Taylor.host.paired) {
            val png = if (d.keepPicture) picture?.let { png(it) } else null
            val id = Taylor.host.assistLook(front, if (d.keepText) text else null, png)
            if (id != null && d.factIfLooked != null) fact = d.factIfLooked
        }
        forget()
        Taylor.page?.run(app.taylor.page.PageBridge.calledUp(fact))
    }

    private fun forget() { text = null; picture = null }

    override fun onHide() {
        Taylor.unregister(this)
        forget()
        gotText = false; gotPicture = false; decided = false
        if (::view.isInitialized) view.removeCallbacks(decideOnce)
        if (::view.isInitialized) view.releasePage(Taylor.page)
        super.onHide()
    }

    override fun stopNow(source: String) { hide() }

    private fun homePackage(): String? = context.packageManager
        .resolveActivity(android.content.Intent(android.content.Intent.ACTION_MAIN)
            .addCategory(android.content.Intent.CATEGORY_HOME), PackageManager.MATCH_DEFAULT_ONLY)
        ?.activityInfo?.packageName

    private fun label(pkg: String?): String? = pkg?.let {
        runCatching { context.packageManager.getApplicationLabel(context.packageManager.getApplicationInfo(it, 0)).toString() }.getOrNull()
    }

    companion object { const val WAIT_MS = 800L; const val OWN_ARG = "app.taylor.own" }

    private fun png(b: Bitmap): ByteArray = ByteArrayOutputStream().also { b.compress(Bitmap.CompressFormat.PNG, 100, it) }.toByteArray()
}
