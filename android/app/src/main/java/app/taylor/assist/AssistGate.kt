package app.taylor.assist

import app.taylor.gate.AppTick
import app.taylor.gate.GateInputs

/** Where a call-up came from. [label] is the app's name as the phone shows it; null when Android didn't say. */
data class CallUp(
    val frontPackage: String?,
    val label: String?,
    val isHome: Boolean,
    val keyguardLocked: Boolean,
    val textArrived: Boolean,
    val pictureArrived: Boolean,
)

enum class Face { LIVE, PAUSED }

data class AssistDecision(
    /** Close at once (lock screen): no mic, nothing read, only [fact]. */
    val closeAtOnce: Boolean,
    val keepText: Boolean,
    val keepPicture: Boolean,
    val face: Face,
    val mayListen: Boolean,
    /** The fact if nothing is kept. When something is kept, [factIfLooked] once serve.py took the look. */
    val fact: String,
    val factIfLooked: String?,
)

/**
 * The assistant role under the owner's switches (PHASE2_ASSISTANT 4.1 and 4.2, decision 6). Pure Kotlin.
 * Text and pictures are kept only with Hands and Real screen on, not paused or stepped away, and (with the App
 * allowlist on) only from a ticked app, the home screen or his own app. The picture also follows his sight.
 */
object AssistGate {
    const val OWN = "app.taylor"

    fun decide(g: GateInputs, c: CallUp, nowMs: Long, stopped: Boolean): AssistDecision {
        if (c.keyguardLocked) return AssistDecision(true, false, false, Face.LIVE, false, Facts.LOCK_SCREEN, null)
        val name = c.label?.takeIf { it.isNotBlank() }
        val plain = when {
            c.isHome -> Facts.FROM_HOME
            name != null -> Facts.over(name)
            else -> Facts.CALLED_UP
        }
        if (g.paused) return AssistDecision(false, false, false, Face.PAUSED, false, plain, null)
        val mayListen = g.ears && !stopped
        val nothingArrived = !c.textArrived && !c.pictureArrived
        val handsOk = g.hands && g.realScreen && !stopped && !g.kidStepped(nowMs)
        if (!handsOk) {
            val fact = if (nothingArrived || g.kidStepped(nowMs)) plain else Facts.HANDS_OFF
            return AssistDecision(false, false, false, Face.LIVE, mayListen, fact, null)
        }
        val appOk = !g.appAllowlist || c.isHome || c.frontPackage == OWN || g.tick(c.frontPackage) != AppTick.NOT
        if (!appOk) {
            val fact = if (nothingArrived) plain else if (name != null) Facts.overNoLook(name) else plain
            return AssistDecision(false, false, false, Face.LIVE, mayListen, fact, null)
        }
        val keepText = c.textArrived
        val keepPicture = c.pictureArrived && g.sight != "words"
        val looked = if (keepText || keepPicture) {
            when {
                c.isHome -> "[They called you up from the home screen and you got a look at what was on it.]"
                name != null -> Facts.overWithLook(name)
                else -> "[They called you up and you got a look at their screen.]"
            }
        } else null
        return AssistDecision(false, keepText, keepPicture, Face.LIVE, mayListen, plain, looked)
    }
}

/** Decision 4: his own window over the phone, never with the owner's screen. */
object OwnSessionPolicy {
    fun mayShow(g: GateInputs, nowMs: Long, stopped: Boolean, roleHeld: Boolean): Boolean =
        roleHeld && g.hands && g.phoneShow && !g.paused && !g.quiet && !stopped && !g.kidStepped(nowMs)
}

/** Decision 9: at start-up, his service starts only if it was running when the phone went down and Hands or
 *  Ears was on then; otherwise it waits for the owner. */
object StartPolicy {
    fun onReady(wasRunning: Boolean, handsWasOn: Boolean, earsWasOn: Boolean): Boolean =
        wasRunning && (handsWasOn || earsWasOn)
}
