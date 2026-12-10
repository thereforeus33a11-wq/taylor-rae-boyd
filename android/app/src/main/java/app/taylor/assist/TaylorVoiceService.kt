package app.taylor.assist

import android.os.Bundle
import android.service.voice.VoiceInteractionService
import app.taylor.Taylor
import app.taylor.check.DeviceChecks
import app.taylor.service.RunState
import app.taylor.service.TaylorService

/** Bound by Android while he holds the phone's assistant role. */
class TaylorVoiceService : VoiceInteractionService() {

    override fun onReady() {
        super.onReady()
        instance = this
        val rs = RunState(this)
        // roleKnown is set only once his page has the fact (review S5)
        if (!rs.roleKnown) Taylor.fact(Facts.ROLE_HELD, onDelivered = { rs.roleKnown = true })
        val start = StartPolicy.onReady(rs.wasRunning, rs.handsWasOn, rs.earsWasOn)
        DeviceChecks.note(this, "check6.onReady", if (start) "starting his service" else "waiting for the owner")
        if (start) runCatching { TaylorService.start(this) }
            .onFailure { DeviceChecks.note(this, "check6.onReady", "start refused: ${it.javaClass.simpleName}") }
    }

    override fun onShutdown() {
        instance = null
        val rs = RunState(this)
        if (rs.roleKnown && !isActiveService(this, android.content.ComponentName(this, TaylorVoiceService::class.java))) {
            rs.roleKnown = false
            Taylor.fact(Facts.ROLE_GONE)
        }
        super.onShutdown()
    }

    /** Decision 4: his own window, never with the owner's screen (no assist or screenshot flags, ever). */
    fun showOwn(): Boolean {
        val ok = OwnSessionPolicy.mayShow(Taylor.gate.current(), System.currentTimeMillis(), Taylor.stopped, true)
        if (ok) showSession(Bundle().apply { putBoolean(TaylorSession.OWN_ARG, true) }, 0)
        return ok
    }

    companion object {
        @Volatile var instance: TaylorVoiceService? = null
            private set
    }
}
