package app.taylor.page

import app.taylor.gate.GateInputs

/**
 * Whether his page may have the mic or camera it asks for (review M1, S7). Pure Kotlin.
 * - Never after a Stop, never while paused (paired or not), never to anything but his own page.
 * - Paired: the house's Ears switch rules the mic and Eyes the camera.
 * - Not paired yet (the app can't read those switches): only with the owner's OK for this process. The page's
 *   own Ears and Eyes switches still decide on the page side.
 */
object MediaGate {
    data class Ask(val audio: Boolean, val video: Boolean)

    fun allowed(ask: Ask, ownPage: Boolean, stopped: Boolean, paired: Boolean, g: GateInputs, ownerOk: Boolean): Ask {
        if (!ownPage || stopped || g.paused) return Ask(false, false)
        if (!paired) return if (ownerOk) ask else Ask(false, false)
        return Ask(ask.audio && g.ears, ask.video && g.eyes)
    }
}
