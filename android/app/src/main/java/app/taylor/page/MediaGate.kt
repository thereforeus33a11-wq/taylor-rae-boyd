package app.taylor.page

import app.taylor.gate.GateInputs

/**
 * Whether his page may have the mic or camera it asks for (review M1, S7). Pure Kotlin.
 * - Never after a Stop, never while paused, never to anything but his own page, and never to a page from a serve.py
 *   that hasn't proved itself (review FIX3 N1: a squatter on the port gets nothing, owner's OK or not).
 * - Host channel up (slice 2): the house's Ears switch rules the mic and Eyes the camera.
 * - Proven but no host channel yet (the app can't read those switches): only with the owner's OK for this process.
 *   The page's own Ears and Eyes switches still decide on the page side.
 */
object MediaGate {
    data class Ask(val audio: Boolean, val video: Boolean)

    fun allowed(ask: Ask, ownPage: Boolean, stopped: Boolean, proven: Boolean, paired: Boolean, g: GateInputs,
                ownerOk: Boolean): Ask {
        if (!ownPage || stopped || !proven || g.paused) return Ask(false, false)
        if (!paired) return if (ownerOk) ask else Ask(false, false)
        return Ask(ask.audio && g.ears, ask.video && g.eyes)
    }
}
